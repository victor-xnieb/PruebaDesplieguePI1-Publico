from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import Student, UserRole


class AccessControlTest(TestCase):
    def setUp(self):
        self.student_user = User.objects.create_user(username="estudiante1", password="clave123")
        UserRole.objects.create(user=self.student_user, role=UserRole.STUDENT)

        self.teacher_user = User.objects.create_user(username="profesor1", password="profe123")
        UserRole.objects.create(user=self.teacher_user, role=UserRole.TEACHER)

        self.admin_user = User.objects.create_user(username="admin1", password="admin123")
        UserRole.objects.create(user=self.admin_user, role=UserRole.ADMIN)

    def test_role_selection_page_renders(self):
        response = self.client.get(reverse("tasks:role_selection"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Selecciona tu perfil")
        self.assertContains(response, "Estudiante")
        self.assertContains(response, "Profesor")
        self.assertContains(response, "Administrador")

    def test_selecting_role_redirects_to_login(self):
        response = self.client.post(reverse("tasks:role_selection"), {"role": UserRole.STUDENT})

        self.assertRedirects(response, reverse("tasks:role_login"))
        self.assertEqual(self.client.session["selected_role"], UserRole.STUDENT)

    def test_login_page_requires_role_selection(self):
        response = self.client.get(reverse("tasks:role_login"))

        self.assertRedirects(response, reverse("tasks:role_selection"))

    def test_login_success_with_matching_role(self):
        session = self.client.session
        session["selected_role"] = UserRole.STUDENT
        session.save()

        response = self.client.post(
            reverse("tasks:role_login"),
            {"username": "estudiante1", "password": "clave123"},
        )

        self.assertRedirects(response, reverse("tasks:access_success"), fetch_redirect_response=False)
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.student_user.id)

    def test_login_fails_when_user_does_not_exist(self):
        session = self.client.session
        session["selected_role"] = UserRole.STUDENT
        session.save()

        response = self.client.post(
            reverse("tasks:role_login"),
            {"username": "no_existe", "password": "clave123"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "El usuario no existe.")

    def test_login_fails_when_password_is_incorrect(self):
        session = self.client.session
        session["selected_role"] = UserRole.STUDENT
        session.save()

        response = self.client.post(
            reverse("tasks:role_login"),
            {"username": "estudiante1", "password": "incorrecta"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "La contrasena es incorrecta.")

    def test_login_fails_when_role_does_not_match(self):
        session = self.client.session
        session["selected_role"] = UserRole.ADMIN
        session.save()

        response = self.client.post(
            reverse("tasks:role_login"),
            {"username": "estudiante1", "password": "clave123"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Este usuario no tiene permisos para ingresar con el rol seleccionado.")

    def test_teacher_dashboard_links_to_professor_academic_panel(self):
        self.client.force_login(self.teacher_user)

        response = self.client.get(reverse("tasks:teacher_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("tasks:professor_dashboard"))


class StudentRegistrationTest(TestCase):
    def test_register_student_success(self):
        pdf_file = SimpleUploadedFile("documento_juan.pdf", b"%PDF-1.4 ejemplo", content_type="application/pdf")
        response = self.client.post(
            reverse("tasks:register_student"),
            {
                "first_name": "Juan",
                "last_name": "Perez",
                "email": "juan@example.com",
                "phone_number": "3001234567",
                "document_file": pdf_file,
                "eps": "Sura",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Student.objects.count(), 1)
        student = Student.objects.get()
        self.assertEqual(student.name, "Juan Perez")
        self.assertEqual(student.code, "documento_juan.pdf")
        self.assertEqual(student.program, "Pendiente de asignacion")
        self.assertEqual(student.academic_load, 0)
        self.assertEqual(student.email, "juan@example.com")
        self.assertEqual(student.phone_number, "3001234567")
        self.assertEqual(student.eps, "Sura")
        self.assertIn("student_documents/", student.document_file.name)
        self.assertTrue(student.document_file.name.endswith(".pdf"))

    def test_register_student_fail_missing_fields(self):
        response = self.client.post(
            reverse("tasks:register_student"),
            {
                "first_name": "",
                "last_name": "",
                "email": "",
                "phone_number": "",
                "eps": "",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Completa todos los campos obligatorios para continuar.")
        self.assertEqual(Student.objects.count(), 0)

    def test_register_student_duplicate_code(self):
        Student.objects.create(
            name="Juan Perez",
            code="documento_juan.pdf",
            program="Pendiente de asignacion",
            academic_load=0,
            first_name="Juan",
            last_name="Perez",
            document_name="documento_juan.pdf",
            eps="Sura",
        )

        pdf_file = SimpleUploadedFile("documento_juan.pdf", b"%PDF-1.4 duplicado", content_type="application/pdf")
        self.client.post(
            reverse("tasks:register_student"),
            {
                "first_name": "Pedro",
                "last_name": "Lopez",
                "email": "pedro@example.com",
                "phone_number": "3110000000",
                "document_file": pdf_file,
                "eps": "Sura",
            },
        )

        self.assertEqual(Student.objects.count(), 1)

    def test_success_page_shows_registered_student(self):
        pdf_file = SimpleUploadedFile("documento_luisa.pdf", b"%PDF-1.4 luisa", content_type="application/pdf")
        response = self.client.post(
            reverse("tasks:register_student"),
            {
                "first_name": "Luisa",
                "last_name": "Ramirez",
                "email": "luisa@example.com",
                "phone_number": "3201234567",
                "document_file": pdf_file,
                "eps": "Sanitas",
            },
        )

        self.assertRedirects(response, reverse("tasks:success"), fetch_redirect_response=False)
        success_response = self.client.get(reverse("tasks:success"))
        self.assertContains(success_response, "Luisa Ramirez")
        self.assertContains(success_response, "Sanitas")
        self.assertContains(success_response, "documento_luisa.pdf")

    def test_register_student_rejects_non_pdf_file(self):
        text_file = SimpleUploadedFile("documento.txt", b"texto plano", content_type="text/plain")

        response = self.client.post(
            reverse("tasks:register_student"),
            {
                "first_name": "Luisa",
                "last_name": "Ramirez",
                "email": "luisa@example.com",
                "phone_number": "3201234567",
                "document_file": text_file,
                "eps": "Sanitas",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "El documento debe cargarse en formato PDF.")
        self.assertEqual(Student.objects.count(), 0)

    def test_register_student_page_exposes_teacher_navigation_links(self):
        teacher_user = User.objects.create_user(username="profesor2", password="profe123")
        UserRole.objects.create(user=teacher_user, role=UserRole.TEACHER)
        self.client.force_login(teacher_user)

        response = self.client.get(reverse("tasks:register_student"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Volver al menu principal")
        self.assertContains(response, reverse("tasks:teacher_dashboard"))
        self.assertContains(response, reverse("tasks:professor_dashboard"))
