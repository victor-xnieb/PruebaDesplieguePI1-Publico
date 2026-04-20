from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from tasks.models import AcademicAlert, Case, Student
from tasks.services.academic_alert_service import (
    get_active_alerts_for_user,
    validate_deadline_alerts,
)


class AcademicAlertServiceTestCase(TestCase):
    def setUp(self):
        self.professor = get_user_model().objects.create_user(
            username="profesor.alertas",
            password="secret123",
        )
        self.student_user = get_user_model().objects.create_user(
            username="estudiante.alertas",
            password="secret123",
        )
        self.student = Student.objects.create(
            user=self.student_user,
            name="Laura Garcia",
            code="2026301",
            program="Derecho",
            academic_load=16,
        )

    def _create_case(self, code, due_date, status=Case.Status.IN_PROGRESS):
        return Case.objects.create(
            code=code,
            title=f"Caso {code}",
            description="Caso usado para validar alertas academicas.",
            legal_area="Civil",
            status=status,
            priority=Case.Priority.HIGH,
            due_date=due_date,
            student=self.student,
            professor=self.professor,
        )

    def test_validate_deadline_alerts_creates_upcoming_alert_for_student_and_professor(self):
        today = timezone.localdate()
        academic_case = self._create_case("CJ-AL-100", today + timedelta(days=2))

        created_alerts = validate_deadline_alerts(today=today, upcoming_window_days=3)

        self.assertEqual(len(created_alerts), 2)
        self.assertEqual(AcademicAlert.objects.count(), 2)
        recipients = set(AcademicAlert.objects.values_list("recipient", flat=True))
        self.assertEqual(recipients, {self.student_user.pk, self.professor.pk})
        alert = AcademicAlert.objects.get(case=academic_case, recipient=self.student_user)
        self.assertEqual(alert.alert_type, AcademicAlert.AlertType.UPCOMING_DEADLINE)
        self.assertEqual(alert.attention_level, AcademicAlert.AttentionLevel.WARNING)
        self.assertTrue(alert.is_active)
        self.assertIn(academic_case.code, alert.title)

    def test_validate_deadline_alerts_creates_overdue_alert_with_critical_attention(self):
        today = timezone.localdate()
        academic_case = self._create_case("CJ-AL-101", today - timedelta(days=1))

        validate_deadline_alerts(today=today)

        alert = AcademicAlert.objects.get(case=academic_case, recipient=self.student_user)
        self.assertEqual(alert.alert_type, AcademicAlert.AlertType.OVERDUE_DEADLINE)
        self.assertEqual(alert.attention_level, AcademicAlert.AttentionLevel.CRITICAL)
        self.assertIn("vencido", alert.message.lower())

    def test_validate_deadline_alerts_is_idempotent(self):
        today = timezone.localdate()
        self._create_case("CJ-AL-102", today + timedelta(days=1))

        validate_deadline_alerts(today=today)
        validate_deadline_alerts(today=today)

        self.assertEqual(AcademicAlert.objects.count(), 2)

    def test_validate_deadline_alerts_ignores_closed_or_distant_cases(self):
        today = timezone.localdate()
        self._create_case("CJ-AL-103", today + timedelta(days=20))
        self._create_case("CJ-AL-104", today - timedelta(days=2), status=Case.Status.CLOSED)

        created_alerts = validate_deadline_alerts(today=today)

        self.assertEqual(created_alerts, [])
        self.assertEqual(AcademicAlert.objects.count(), 0)
        self.assertEqual(list(get_active_alerts_for_user(self.student_user)), [])

    def test_validate_deadline_alerts_deactivates_stale_alerts(self):
        today = timezone.localdate()
        academic_case = self._create_case("CJ-AL-105", today + timedelta(days=1))
        validate_deadline_alerts(today=today)

        academic_case.status = Case.Status.CLOSED
        academic_case.save(update_fields=["status"])
        validate_deadline_alerts(today=today)

        self.assertFalse(
            AcademicAlert.objects.get(case=academic_case, recipient=self.student_user).is_active
        )
