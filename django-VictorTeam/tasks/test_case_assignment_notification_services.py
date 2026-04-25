from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from tasks.models import Case, CaseAssignmentNotification, Student
from tasks.services.case_assignment_notification_service import (
    get_new_case_notifications_for_user,
)


class CaseAssignmentNotificationServiceTestCase(TestCase):
    def setUp(self):
        self.professor = get_user_model().objects.create_user(
            username="profesor.notificaciones",
            password="secret123",
            first_name="Diego",
            last_name="Cortes",
        )
        self.other_professor = get_user_model().objects.create_user(
            username="profesora.notificaciones",
            password="secret123",
            first_name="Paula",
            last_name="Benitez",
        )
        self.student_user = get_user_model().objects.create_user(
            username="estudiante.notificaciones",
            password="secret123",
        )
        self.other_student_user = get_user_model().objects.create_user(
            username="otro.estudiante.notificaciones",
            password="secret123",
        )
        self.student = Student.objects.create(
            user=self.student_user,
            name="Maria Perez",
            code="2026501",
            program="Derecho",
            academic_load=18,
        )
        self.other_student = Student.objects.create(
            user=self.other_student_user,
            name="Carlos Rojas",
            code="2026502",
            program="Derecho",
            academic_load=17,
        )

    def test_creates_notification_for_student_when_case_is_assigned(self):
        academic_case = Case.objects.create(
            code="CJ-NT-100",
            title="Division de bienes",
            description="Caso de prueba para asignacion.",
            legal_area="Civil",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=7),
            student=self.student,
            professor=self.professor,
        )

        notifications = list(get_new_case_notifications_for_user(self.student_user))

        self.assertEqual(len(notifications), 1)
        notification = notifications[0]
        self.assertEqual(notification.case, academic_case)
        self.assertEqual(
            notification.notification_type,
            CaseAssignmentNotification.NotificationType.ASSIGNED,
        )
        self.assertIn("nuevo caso", notification.title.lower())
        self.assertIn(academic_case.code, notification.message)

    def test_creates_notification_for_professor_when_case_is_reassigned(self):
        academic_case = Case.objects.create(
            code="CJ-NT-101",
            title="Conciliacion",
            description="Caso de prueba para reasignacion.",
            legal_area="Civil",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.MEDIUM,
            due_date=timezone.localdate() + timedelta(days=10),
            student=self.student,
            professor=self.professor,
        )
        CaseAssignmentNotification.objects.all().delete()

        academic_case.student = self.other_student
        academic_case.professor = self.other_professor
        academic_case.save()

        professor_notifications = list(get_new_case_notifications_for_user(self.other_professor))

        self.assertEqual(len(professor_notifications), 1)
        notification = professor_notifications[0]
        self.assertEqual(
            notification.notification_type,
            CaseAssignmentNotification.NotificationType.REASSIGNED,
        )
        self.assertIn(academic_case.code, notification.message)
        self.assertIn(self.other_student.name, notification.message)

    def test_returns_no_notifications_for_user_without_new_assignments(self):
        notifications = list(get_new_case_notifications_for_user(self.professor))

        self.assertEqual(notifications, [])

    def test_does_not_create_new_notification_when_case_is_saved_without_reassignment(self):
        academic_case = Case.objects.create(
            code="CJ-NT-102",
            title="Custodia",
            description="Caso de prueba sin reasignacion.",
            legal_area="Familiar",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.LOW,
            due_date=timezone.localdate() + timedelta(days=12),
            student=self.student,
            professor=self.professor,
        )
        CaseAssignmentNotification.objects.all().delete()

        academic_case.status = Case.Status.PENDING
        academic_case.save()

        self.assertEqual(CaseAssignmentNotification.objects.count(), 0)
