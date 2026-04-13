from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tasks.models import Case, Student, UserRole


class StudentMetricsViewTestCase(TestCase):
    def setUp(self):
        self.professor = get_user_model().objects.create_user(
            username="profesor.vista.metricas",
            password="secret123",
        )
        self.student_user = get_user_model().objects.create_user(
            username="estudiante.vista",
            password="secret123",
        )
        UserRole.objects.create(user=self.student_user, role=UserRole.STUDENT)
        self.other_student_user = get_user_model().objects.create_user(
            username="otro.vista",
            password="secret123",
        )
        UserRole.objects.create(user=self.other_student_user, role=UserRole.STUDENT)
        self.teacher_user = get_user_model().objects.create_user(
            username="profesor.sin.permiso",
            password="secret123",
        )
        UserRole.objects.create(user=self.teacher_user, role=UserRole.TEACHER)

        self.student = Student.objects.create(
            user=self.student_user,
            name="Laura Garcia",
            code="2026020",
            program="Derecho",
            academic_load=16,
        )
        self.other_student = Student.objects.create(
            user=self.other_student_user,
            name="Carlos Rojas",
            code="2026021",
            program="Derecho",
            academic_load=15,
        )
        self.case = Case.objects.create(
            code="CIV-220",
            title="Responsabilidad civil contractual",
            description="Caso civil en seguimiento.",
            legal_area="Civil",
            status=Case.Status.CLOSED,
            priority=Case.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=3),
            student=self.student,
            professor=self.professor,
        )
        self.other_case = Case.objects.create(
            code="LAB-404",
            title="Caso ajeno",
            description="Caso de otro estudiante.",
            legal_area="Laboral",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.MEDIUM,
            due_date=timezone.localdate() + timedelta(days=7),
            student=self.other_student,
            professor=self.professor,
        )

    def test_student_metrics_view_renders_logged_student_metrics(self):
        self.client.force_login(self.student_user)

        response = self.client.get(reverse("tasks:student_academic_metrics"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "academic/student_metrics.html")
        self.assertContains(response, "Volver al menu principal")
        self.assertContains(response, "Metricas academicas")
        self.assertContains(response, "Casos asignados")
        self.assertContains(response, "Casos cerrados")
        self.assertContains(response, "Tiempo promedio de atencion")
        self.assertContains(response, 'name="start_date"')
        self.assertContains(response, 'name="end_date"')
        self.assertContains(response, 'name="legal_area"')
        self.assertContains(response, self.case.code)
        self.assertNotContains(response, self.other_case.code)

    def test_student_metrics_view_shows_empty_state_for_filters_without_cases(self):
        self.client.force_login(self.student_user)
        future_date = (timezone.localdate() + timedelta(days=30)).isoformat()

        response = self.client.get(
            reverse("tasks:student_academic_metrics"),
            {"start_date": future_date},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No existen registros disponibles")
        self.assertNotContains(response, "Casos asignados</span>")

    def test_student_cannot_access_another_student_metrics(self):
        self.client.force_login(self.student_user)

        response = self.client.get(
            reverse("tasks:student_academic_metrics_detail", args=[self.other_student.pk])
        )

        self.assertEqual(response.status_code, 403)
        self.assertContains(response, "No tienes permisos suficientes", status_code=403)
        self.assertNotContains(response, self.other_case.code, status_code=403)

    def test_non_student_role_cannot_access_student_metrics(self):
        self.client.force_login(self.teacher_user)

        response = self.client.get(reverse("tasks:student_academic_metrics"))

        self.assertEqual(response.status_code, 403)
        self.assertContains(response, "No tienes permisos suficientes", status_code=403)

    def test_student_dashboard_links_to_academic_metrics(self):
        self.client.force_login(self.student_user)

        response = self.client.get(reverse("tasks:student_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("tasks:student_academic_metrics"))
