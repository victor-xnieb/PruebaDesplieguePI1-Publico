from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tasks.models import AcademicAlert, Case, Student, UserRole


class AcademicAlertViewTestCase(TestCase):
    def setUp(self):
        self.professor = get_user_model().objects.create_user(
            username="profesor.alertas.vista",
            password="secret123",
        )
        UserRole.objects.create(user=self.professor, role=UserRole.TEACHER)
        self.student_user = get_user_model().objects.create_user(
            username="estudiante.alertas.vista",
            password="secret123",
        )
        UserRole.objects.create(user=self.student_user, role=UserRole.STUDENT)
        self.other_user = get_user_model().objects.create_user(
            username="otro.alertas.vista",
            password="secret123",
        )
        UserRole.objects.create(user=self.other_user, role=UserRole.STUDENT)
        self.student = Student.objects.create(
            user=self.student_user,
            name="Maria Perez",
            code="2026401",
            program="Derecho",
            academic_load=18,
        )
        self.case = Case.objects.create(
            code="CJ-VW-100",
            title="Division de bienes",
            description="Caso con plazo proximo.",
            legal_area="Civil",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=2),
            student=self.student,
            professor=self.professor,
        )

    def test_student_alerts_view_generates_and_shows_only_own_alerts(self):
        self.client.force_login(self.student_user)

        response = self.client.get(reverse("tasks:academic_alerts"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "academic/academic_alerts.html")
        self.assertContains(response, "Alertas academicas")
        self.assertContains(response, self.case.code)
        self.assertContains(response, "Plazo proximo")
        self.assertContains(response, reverse("tasks:student_dashboard"))
        self.assertNotContains(response, "No existen alertas activas")

    def test_professor_alerts_view_generates_and_shows_related_alerts(self):
        self.client.force_login(self.professor)

        response = self.client.get(reverse("tasks:academic_alerts"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.case.code)
        self.assertContains(response, self.student.name)
        self.assertContains(response, reverse("tasks:teacher_dashboard"))

    def test_alerts_view_shows_empty_state_for_user_without_active_alerts(self):
        self.client.force_login(self.other_user)

        response = self.client.get(reverse("tasks:academic_alerts"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No existen alertas activas")
        self.assertNotContains(response, self.case.code)

    def test_overdue_alert_is_rendered_with_critical_attention(self):
        self.case.due_date = timezone.localdate() - timedelta(days=1)
        self.case.save(update_fields=["due_date"])
        self.client.force_login(self.student_user)

        response = self.client.get(reverse("tasks:academic_alerts"))

        self.assertContains(response, "Plazo vencido")
        self.assertContains(response, "alert-card--critical")

    def test_alert_view_exposes_menu_links_from_dashboards(self):
        self.client.force_login(self.student_user)
        student_response = self.client.get(reverse("tasks:student_dashboard"))
        self.assertContains(student_response, reverse("tasks:academic_alerts"))

        self.client.force_login(self.professor)
        professor_response = self.client.get(reverse("tasks:teacher_dashboard"))
        self.assertContains(professor_response, reverse("tasks:academic_alerts"))

    def test_inactive_alerts_are_not_shown(self):
        AcademicAlert.objects.create(
            case=self.case,
            recipient=self.student_user,
            alert_type=AcademicAlert.AlertType.UPCOMING_DEADLINE,
            attention_level=AcademicAlert.AttentionLevel.WARNING,
            title="Alerta inactiva",
            message="Esta alerta no debe mostrarse.",
            due_date_snapshot=self.case.due_date,
            is_active=False,
        )
        self.case.status = Case.Status.CLOSED
        self.case.save(update_fields=["status"])
        self.client.force_login(self.student_user)

        response = self.client.get(reverse("tasks:academic_alerts"))

        self.assertContains(response, "No existen alertas activas")
        self.assertNotContains(response, "Alerta inactiva")
