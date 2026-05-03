from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from tasks.models import Student, UserRole


class UserManagementViewsTestCase(TestCase):
    def setUp(self):
        user_model = get_user_model()

        self.admin_user = user_model.objects.create_user(
            username="admin.personal",
            password="secret123",
            first_name="Admin",
            last_name="Principal",
            email="admin@icesi.edu.co",
        )
        UserRole.objects.create(user=self.admin_user, role=UserRole.ADMIN)

        self.teacher_user = user_model.objects.create_user(
            username="profesor.personal",
            password="secret123",
            first_name="Paula",
            last_name="Rincon",
            email="profesor@icesi.edu.co",
        )
        UserRole.objects.create(user=self.teacher_user, role=UserRole.TEACHER)

        self.student_user = user_model.objects.create_user(
            username="estudiante.personal",
            password="secret123",
            first_name="Maria",
            last_name="Lopez",
            email="maria@icesi.edu.co",
        )
        UserRole.objects.create(user=self.student_user, role=UserRole.STUDENT)

        self.student_profile = Student.objects.create(
            user=self.student_user,
            name="Maria Lopez",
            code="2026999",
            program="Derecho",
            academic_load=16,
            first_name="Maria",
            last_name="Lopez",
            email="maria@icesi.edu.co",
            phone_number="3001234567",
            eps="Sura",
            address="Calle 1 # 2-3",
            city="Cali",
            emergency_contact="Ana Lopez - 3115556677",
        )

    def test_admin_can_access_user_directory(self):
        self.client.force_login(self.admin_user)

        response = self.client.get(reverse("tasks:user_directory"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Gestion de usuarios")
        self.assertContains(response, reverse("tasks:internal_user_register"))
        self.assertContains(response, self.student_user.username)
        self.assertContains(response, self.teacher_user.username)
        self.assertContains(response, reverse("tasks:personal_data_update", args=[self.student_user.id]))

    def test_admin_can_register_internal_user_with_role(self):
        self.client.force_login(self.admin_user)

        response = self.client.post(
            reverse("tasks:internal_user_register"),
            {
                "username": "coordinador.hu11",
                "first_name": "Laura",
                "last_name": "Mejia",
                "email": "laura.mejia@icesi.edu.co",
                "role": UserRole.TEACHER,
                "password": "clave123",
            },
        )

        self.assertEqual(response.status_code, 200)
        created_user = get_user_model().objects.get(username="coordinador.hu11")
        self.assertEqual(created_user.email, "laura.mejia@icesi.edu.co")
        self.assertTrue(created_user.is_staff)
        self.assertEqual(created_user.role_profile.role, UserRole.TEACHER)
        self.assertContains(response, "fue creado correctamente")

    def test_internal_user_registration_requires_mandatory_fields(self):
        self.client.force_login(self.admin_user)

        response = self.client.post(reverse("tasks:internal_user_register"), {})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Este campo es obligatorio.")
        self.assertFalse(get_user_model().objects.filter(username="").exists())

    def test_internal_user_registration_rejects_duplicate_username(self):
        self.client.force_login(self.admin_user)

        response = self.client.post(
            reverse("tasks:internal_user_register"),
            {
                "username": self.teacher_user.username,
                "first_name": "Pedro",
                "last_name": "Torres",
                "email": "pedro.torres@icesi.edu.co",
                "role": UserRole.TEACHER,
                "password": "clave123",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "Ya existe un usuario registrado con ese correo o identificador.",
        )
        self.assertFalse(
            get_user_model().objects.filter(email="pedro.torres@icesi.edu.co").exists()
        )

    def test_internal_user_registration_rejects_duplicate_email(self):
        self.client.force_login(self.admin_user)

        response = self.client.post(
            reverse("tasks:internal_user_register"),
            {
                "username": "nuevo.hu11",
                "first_name": "Pedro",
                "last_name": "Torres",
                "email": self.teacher_user.email,
                "role": UserRole.TEACHER,
                "password": "clave123",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "Ya existe un usuario registrado con ese correo o identificador.",
        )
        self.assertFalse(get_user_model().objects.filter(username="nuevo.hu11").exists())

    def test_internal_user_registration_rejects_invalid_role(self):
        self.client.force_login(self.admin_user)

        response = self.client.post(
            reverse("tasks:internal_user_register"),
            {
                "username": "estudiante.interno",
                "first_name": "Ana",
                "last_name": "Lopez",
                "email": "ana.lopez@icesi.edu.co",
                "role": UserRole.STUDENT,
                "password": "clave123",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Selecciona un rol valido.")
        self.assertFalse(
            get_user_model().objects.filter(username="estudiante.interno").exists()
        )

    def test_teacher_cannot_register_internal_users(self):
        self.client.force_login(self.teacher_user)

        response = self.client.get(reverse("tasks:internal_user_register"))

        self.assertEqual(response.status_code, 403)
        self.assertContains(
            response,
            "No tienes permisos suficientes para registrar usuarios internos.",
            status_code=403,
        )

    def test_teacher_directory_only_lists_student_profiles(self):
        self.client.force_login(self.teacher_user)

        response = self.client.get(reverse("tasks:user_directory"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.student_user.username)
        self.assertNotContains(response, self.admin_user.username)
        self.assertNotContains(response, self.teacher_user.username)

    def test_student_cannot_access_user_directory(self):
        self.client.force_login(self.student_user)

        response = self.client.get(reverse("tasks:user_directory"))

        self.assertEqual(response.status_code, 403)
        self.assertContains(
            response,
            "No tienes permisos suficientes para gestionar usuarios.",
            status_code=403,
        )

    def test_teacher_can_update_student_personal_data(self):
        self.client.force_login(self.teacher_user)

        response = self.client.post(
            reverse("tasks:personal_data_update", args=[self.student_user.id]),
            {
                "first_name": "Maria Fernanda",
                "last_name": "Lopez Riascos",
                "email": "maria.fernanda@icesi.edu.co",
                "phone_number": "3159987766",
                "address": "Carrera 99 # 10-20",
                "city": "Cali",
                "eps": "Sanitas",
                "emergency_contact": "Carlos Lopez - 3209981122",
            },
        )

        self.assertRedirects(
            response,
            reverse("tasks:personal_data_update", args=[self.student_user.id]) + "?updated=1",
            fetch_redirect_response=False,
        )
        self.student_user.refresh_from_db()
        self.student_profile.refresh_from_db()
        self.assertEqual(self.student_user.first_name, "Maria Fernanda")
        self.assertEqual(self.student_user.last_name, "Lopez Riascos")
        self.assertEqual(self.student_user.email, "maria.fernanda@icesi.edu.co")
        self.assertEqual(self.student_profile.phone_number, "3159987766")
        self.assertEqual(self.student_profile.address, "Carrera 99 # 10-20")
        self.assertEqual(self.student_profile.city, "Cali")
        self.assertEqual(self.student_profile.eps, "Sanitas")
        self.assertEqual(self.student_profile.emergency_contact, "Carlos Lopez - 3209981122")
        self.assertEqual(self.student_profile.name, "Maria Fernanda Lopez Riascos")

    def test_invalid_personal_data_update_shows_field_errors(self):
        self.client.force_login(self.teacher_user)

        response = self.client.post(
            reverse("tasks:personal_data_update", args=[self.student_user.id]),
            {
                "first_name": "Maria",
                "last_name": "",
                "email": "correo-invalido",
                "phone_number": "31A55",
                "address": "",
                "city": "",
                "eps": "Sura",
                "emergency_contact": "Ana Lopez",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ingresa un correo electronico valido.")
        self.assertContains(response, "Ingresa un numero de telefono valido de solo digitos.")
        self.assertContains(response, "Este campo es obligatorio.")
        self.student_user.refresh_from_db()
        self.student_profile.refresh_from_db()
        self.assertEqual(self.student_user.last_name, "Lopez")
        self.assertEqual(self.student_profile.address, "Calle 1 # 2-3")

    def test_teacher_cannot_edit_admin_personal_data(self):
        self.client.force_login(self.teacher_user)

        response = self.client.get(reverse("tasks:personal_data_update", args=[self.admin_user.id]))

        self.assertEqual(response.status_code, 403)
        self.assertContains(
            response,
            "No tienes permisos suficientes para editar los datos personales de este usuario.",
            status_code=403,
        )
        self.assertNotContains(response, "Guardar cambios", status_code=403)
