from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tasks.models import Case, CaseAssignmentNotification, Student, UserRole


class CaseAssignmentNotificationDashboardViewTestCase(TestCase):
    def setUp(self):
        self.professor = get_user_model().objects.create_user(
            username="profesor.dashboard.notificacion",
            password="secret123",
        )
        UserRole.objects.create(user=self.professor, role=UserRole.TEACHER)
        self.student_user = get_user_model().objects.create_user(
            username="estudiante.dashboard.notificacion",
            password="secret123",
        )
        UserRole.objects.create(user=self.student_user, role=UserRole.STUDENT)
        self.student = Student.objects.create(
            user=self.student_user,
            name="Maria Perez",
            code="2026701",
            program="Derecho",
            academic_load=18,
        )

    def test_student_dashboard_renders_generated_assignment_notification(self):
        academic_case = Case.objects.create(
            code="CJ-DB-100",
            title="Division de bienes",
            description="Caso para dashboard del estudiante.",
            legal_area="Civil",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=7),
            student=self.student,
            professor=self.professor,
        )
        self.client.force_login(self.student_user)

        response = self.client.get(reverse("tasks:student_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, academic_case.code)
        self.assertContains(response, "Nuevo caso asignado")

    def test_teacher_dashboard_shows_empty_state_without_new_notifications(self):
        self.client.force_login(self.professor)

        response = self.client.get(reverse("tasks:teacher_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No hay novedades recientes")

    def test_teacher_dashboard_renders_reassignment_notification_when_available(self):
        other_professor = get_user_model().objects.create_user(
            username="profesora.dashboard.notificacion",
            password="secret123",
        )
        UserRole.objects.create(user=other_professor, role=UserRole.TEACHER)
        other_student_user = get_user_model().objects.create_user(
            username="otro.estudiante.dashboard.notificacion",
            password="secret123",
        )
        UserRole.objects.create(user=other_student_user, role=UserRole.STUDENT)
        other_student = Student.objects.create(
            user=other_student_user,
            name="Carlos Rojas",
            code="2026702",
            program="Derecho",
            academic_load=17,
        )
        academic_case = Case.objects.create(
            code="CJ-DB-101",
            title="Conciliacion",
            description="Caso para dashboard del profesor.",
            legal_area="Laboral",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.MEDIUM,
            due_date=timezone.localdate() + timedelta(days=9),
            student=self.student,
            professor=self.professor,
        )
        CaseAssignmentNotification.objects.all().delete()
        academic_case.student = other_student
        academic_case.professor = self.professor
        academic_case.save()
        self.client.force_login(self.professor)

        response = self.client.get(reverse("tasks:teacher_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Caso reasignado")
        self.assertContains(response, academic_case.code)
