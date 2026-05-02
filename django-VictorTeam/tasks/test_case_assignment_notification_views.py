from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tasks.models import Case, CaseAssignmentNotification, Student, UserRole


class CaseAssignmentNotificationViewTestCase(TestCase):
    def setUp(self):
        self.professor = get_user_model().objects.create_user(
            username="profesor.vista.notificacion",
            password="secret123",
            first_name="Diego",
            last_name="Cortes",
        )
        UserRole.objects.create(user=self.professor, role=UserRole.TEACHER)
        self.other_professor = get_user_model().objects.create_user(
            username="profesora.vista.notificacion",
            password="secret123",
            first_name="Paula",
            last_name="Benitez",
        )
        UserRole.objects.create(user=self.other_professor, role=UserRole.TEACHER)
        self.student_user = get_user_model().objects.create_user(
            username="estudiante.vista.notificacion",
            password="secret123",
        )
        UserRole.objects.create(user=self.student_user, role=UserRole.STUDENT)
        self.other_student_user = get_user_model().objects.create_user(
            username="otro.estudiante.vista.notificacion",
            password="secret123",
        )
        UserRole.objects.create(user=self.other_student_user, role=UserRole.STUDENT)
        self.student = Student.objects.create(
            user=self.student_user,
            name="Maria Perez",
            code="2026601",
            program="Derecho",
            academic_load=18,
        )
        self.other_student = Student.objects.create(
            user=self.other_student_user,
            name="Carlos Rojas",
            code="2026602",
            program="Derecho",
            academic_load=16,
        )

    def test_student_can_view_new_case_notifications(self):
        academic_case = Case.objects.create(
            code="CJ-NV-100",
            title="Division de bienes",
            description="Caso para probar la vista de notificaciones.",
            legal_area="Civil",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=6),
            student=self.student,
            professor=self.professor,
        )
        self.client.force_login(self.student_user)

        response = self.client.get(reverse("tasks:case_assignment_notifications"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "academic/case_assignment_notifications.html")
        self.assertContains(response, "Notificaciones de casos")
        self.assertContains(response, academic_case.code)
        self.assertContains(response, "Caso asignado")
        self.assertContains(response, reverse("tasks:student_dashboard"))

    def test_professor_can_view_reassignment_notifications(self):
        academic_case = Case.objects.create(
            code="CJ-NV-101",
            title="Conciliacion",
            description="Caso para probar reasignacion.",
            legal_area="Laboral",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.MEDIUM,
            due_date=timezone.localdate() + timedelta(days=8),
            student=self.student,
            professor=self.professor,
        )
        CaseAssignmentNotification.objects.all().delete()
        academic_case.student = self.other_student
        academic_case.professor = self.other_professor
        academic_case.save()
        self.client.force_login(self.other_professor)

        response = self.client.get(reverse("tasks:case_assignment_notifications"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Caso reasignado")
        self.assertContains(response, academic_case.code)
        self.assertContains(response, self.other_student.name)
        self.assertContains(response, reverse("tasks:teacher_dashboard"))

    def test_view_shows_empty_state_when_there_are_no_new_notifications(self):
        self.client.force_login(self.professor)

        response = self.client.get(reverse("tasks:case_assignment_notifications"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No hay novedades recientes")

    def test_dashboards_expose_navigation_to_notification_page(self):
        self.client.force_login(self.student_user)
        student_response = self.client.get(reverse("tasks:student_dashboard"))
        self.assertContains(student_response, reverse("tasks:case_assignment_notifications"))

        self.client.force_login(self.professor)
        teacher_response = self.client.get(reverse("tasks:teacher_dashboard"))
        self.assertContains(teacher_response, reverse("tasks:case_assignment_notifications"))
