from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tasks.models import AcademicComment, Case, Student, UserRole


class AcademicCommunicationViewTestCase(TestCase):
    def setUp(self):
        self.professor = get_user_model().objects.create_user(
            username="profesor.chat",
            password="secret123",
            first_name="Laura",
            last_name="Medina",
        )
        UserRole.objects.create(user=self.professor, role=UserRole.TEACHER)

        self.other_professor = get_user_model().objects.create_user(
            username="profesor.otro",
            password="secret123",
        )
        UserRole.objects.create(user=self.other_professor, role=UserRole.TEACHER)

        self.student_user = get_user_model().objects.create_user(
            username="estudiante.chat",
            password="secret123",
            first_name="Valentina",
            last_name="Rojas",
        )
        UserRole.objects.create(user=self.student_user, role=UserRole.STUDENT)

        self.other_student_user = get_user_model().objects.create_user(
            username="estudiante.otro",
            password="secret123",
        )
        UserRole.objects.create(user=self.other_student_user, role=UserRole.STUDENT)

        self.student = Student.objects.create(
            user=self.student_user,
            name="Valentina Rojas",
            code="2026301",
            program="Derecho",
            academic_load=16,
        )
        self.other_student = Student.objects.create(
            user=self.other_student_user,
            name="Carlos Salazar",
            code="2026302",
            program="Derecho",
            academic_load=14,
        )

        self.case = Case.objects.create(
            code="CJ-CHAT-01",
            title="Consulta sobre responsabilidad civil",
            description="Caso para pruebas de comunicacion academica.",
            legal_area="Civil",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=7),
            student=self.student,
            professor=self.professor,
        )

        self.first_comment = AcademicComment.objects.create(
            case=self.case,
            author=self.professor,
            message="Primera observacion del profesor.",
        )
        self.second_comment = AcademicComment.objects.create(
            case=self.case,
            author=self.student_user,
            message="Respuesta del estudiante al caso.",
        )
        AcademicComment.objects.filter(pk=self.first_comment.pk).update(
            created_at=timezone.now() - timedelta(days=2)
        )
        AcademicComment.objects.filter(pk=self.second_comment.pk).update(
            created_at=timezone.now() - timedelta(days=1)
        )
        AcademicComment.objects.filter(pk=self.first_comment.pk).update(
            updated_at=timezone.now()
        )

    def test_professor_can_view_real_comments(self):
        self.client.force_login(self.professor)

        response = self.client.get(
            reverse("tasks:case_academic_communication", args=[self.case.code])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Primera observacion del profesor.")
        self.assertContains(response, "Respuesta del estudiante al caso.")
        self.assertEqual(
            [comment.pk for comment in response.context["communication_comments"]],
            [self.first_comment.pk, self.second_comment.pk],
        )

    def test_history_identifies_comments_that_were_edited(self):
        self.client.force_login(self.professor)

        response = self.client.get(
            reverse("tasks:case_academic_communication", args=[self.case.code])
        )

        self.assertContains(response, "Editado")

    def test_student_assigned_to_the_case_can_view_the_page(self):
        self.client.force_login(self.student_user)

        response = self.client.get(
            reverse("tasks:case_academic_communication", args=[self.case.code])
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["communication_forbidden"])

    def test_other_professor_cannot_view_case_communication(self):
        self.client.force_login(self.other_professor)

        response = self.client.get(
            reverse("tasks:case_academic_communication", args=[self.case.code])
        )

        self.assertEqual(response.status_code, 403)
        self.assertTrue(response.context["communication_forbidden"])
        self.assertContains(
            response,
            "No tienes permisos suficientes",
            status_code=403,
        )

    def test_other_student_cannot_view_case_communication(self):
        self.client.force_login(self.other_student_user)

        response = self.client.get(
            reverse("tasks:case_academic_communication", args=[self.case.code])
        )

        self.assertEqual(response.status_code, 403)
        self.assertTrue(response.context["communication_forbidden"])

    def test_professor_can_post_a_new_academic_comment(self):
        self.client.force_login(self.professor)

        response = self.client.post(
            reverse("tasks:case_academic_communication", args=[self.case.code]),
            {"comment": "Nuevo comentario academico del profesor."},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Comentario academico enviado correctamente.")
        self.assertContains(response, "Nuevo comentario academico del profesor.")
        self.assertEqual(
            AcademicComment.objects.filter(case=self.case).count(),
            3,
        )

    def test_author_can_edit_own_comment(self):
        self.client.force_login(self.professor)

        response = self.client.post(
            reverse(
                "tasks:case_academic_communication_edit",
                args=[self.case.code, self.first_comment.pk],
            ),
            {"comment": "Comentario actualizado por el profesor."},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.first_comment.refresh_from_db()
        self.assertEqual(
            self.first_comment.message,
            "Comentario actualizado por el profesor.",
        )
        self.assertContains(response, "Comentario academico actualizado correctamente.")

    def test_author_can_delete_own_comment(self):
        self.client.force_login(self.professor)

        response = self.client.post(
            reverse(
                "tasks:case_academic_communication_delete",
                args=[self.case.code, self.first_comment.pk],
            ),
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            AcademicComment.objects.filter(pk=self.first_comment.pk).exists()
        )
        self.assertContains(response, "Comentario academico eliminado correctamente.")
        self.assertContains(response, "1 comentario registrado en el caso.")

    def test_blank_edit_keeps_user_on_page_and_shows_error(self):
        self.client.force_login(self.professor)

        response = self.client.post(
            reverse(
                "tasks:case_academic_communication_edit",
                args=[self.case.code, self.first_comment.pk],
            ),
            {"comment": "   "},
        )

        self.assertEqual(response.status_code, 200)
        self.first_comment.refresh_from_db()
        self.assertEqual(self.first_comment.message, "Primera observacion del profesor.")
        self.assertContains(response, "El comentario academico no puede estar vacio.")

    def test_user_cannot_edit_comment_from_another_author(self):
        self.client.force_login(self.student_user)

        response = self.client.post(
            reverse(
                "tasks:case_academic_communication_edit",
                args=[self.case.code, self.first_comment.pk],
            ),
            {"comment": "Intento de edicion no autorizado."},
        )

        self.assertEqual(response.status_code, 403)
        self.first_comment.refresh_from_db()
        self.assertEqual(self.first_comment.message, "Primera observacion del profesor.")

    def test_user_cannot_delete_comment_from_another_author(self):
        self.client.force_login(self.student_user)

        response = self.client.post(
            reverse(
                "tasks:case_academic_communication_delete",
                args=[self.case.code, self.first_comment.pk],
            ),
        )

        self.assertEqual(response.status_code, 403)
        self.assertTrue(
            AcademicComment.objects.filter(pk=self.first_comment.pk).exists()
        )

    def test_blank_comment_keeps_user_on_page_and_shows_validation(self):
        self.client.force_login(self.student_user)

        response = self.client.post(
            reverse("tasks:case_academic_communication", args=[self.case.code]),
            {"comment": "   "},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "El comentario academico no puede estar vacio.")
        self.assertEqual(
            AcademicComment.objects.filter(case=self.case).count(),
            2,
        )

    def test_unauthorized_user_cannot_post_comments(self):
        self.client.force_login(self.other_professor)

        response = self.client.post(
            reverse("tasks:case_academic_communication", args=[self.case.code]),
            {"comment": "Intento no autorizado."},
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            AcademicComment.objects.filter(case=self.case).count(),
            2,
        )
