from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from tasks.models import Case, Student
from tasks.services.teacher_dashboard_service import get_professor_dashboard_context


class ProfessorDashboardServiceTestCase(TestCase):
    def setUp(self):
        self.professor = get_user_model().objects.create_user(
            username="profesor.dashboard",
            password="secret123",
        )
        self.other_professor = get_user_model().objects.create_user(
            username="profesora.otra",
            password="secret123",
        )

        self.student_one = Student.objects.create(
            name="Maria Perez",
            code="2026101",
            program="Derecho",
            academic_load=18,
        )
        self.student_two = Student.objects.create(
            name="Carlos Rojas",
            code="2026102",
            program="Derecho",
            academic_load=16,
        )
        self.student_three = Student.objects.create(
            name="Luisa Torres",
            code="2026103",
            program="Derecho",
            academic_load=17,
        )

        self.case_in_progress = Case.objects.create(
            code="CJ-2026-184",
            title="Division de bienes de sociedad conyugal",
            description="Caso civil en seguimiento.",
            legal_area="Civil",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=8),
            is_active=True,
            student=self.student_one,
            professor=self.professor,
        )
        self.case_pending = Case.objects.create(
            code="LAB-115",
            title="Despido sin justa causa",
            description="Caso laboral pendiente.",
            legal_area="Laboral",
            status=Case.Status.PENDING,
            priority=Case.Priority.MEDIUM,
            due_date=timezone.localdate() + timedelta(days=14),
            is_active=True,
            student=self.student_two,
            professor=self.professor,
        )
        self.case_closed = Case.objects.create(
            code="FAM-308",
            title="Custodia y alimentos",
            description="Caso familiar cerrado.",
            legal_area="Familiar",
            status=Case.Status.CLOSED,
            priority=Case.Priority.LOW,
            due_date=timezone.localdate() - timedelta(days=2),
            is_active=False,
            student=self.student_three,
            professor=self.professor,
        )
        self.other_professor_case = Case.objects.create(
            code="CIV-999",
            title="Otro caso ajeno",
            description="No debe aparecer en el panel.",
            legal_area="Civil",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=3),
            is_active=True,
            student=self.student_three,
            professor=self.other_professor,
        )

    def test_dashboard_service_returns_only_active_cases_for_the_logged_professor(self):
        context = get_professor_dashboard_context(self.professor)

        self.assertEqual(
            [academic_case.pk for academic_case in context["cases"]],
            [self.case_in_progress.pk, self.case_pending.pk],
        )

    def test_dashboard_service_filters_cases_by_student_name(self):
        context = get_professor_dashboard_context(self.professor, search="maria")

        self.assertEqual(
            [academic_case.pk for academic_case in context["cases"]],
            [self.case_in_progress.pk],
        )

    def test_dashboard_service_filters_cases_by_status(self):
        context = get_professor_dashboard_context(self.professor, status=Case.Status.PENDING)

        self.assertEqual(
            [academic_case.pk for academic_case in context["cases"]],
            [self.case_pending.pk],
        )
