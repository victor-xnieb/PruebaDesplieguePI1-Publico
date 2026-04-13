from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tasks.models import Case, Student


class ProfessorDashboardViewTestCase(TestCase):
    def setUp(self):
        self.professor = get_user_model().objects.create_user(
            username="profesor.panel",
            password="secret123",
            first_name="Diego",
            last_name="Cortes",
        )
        self.other_professor = get_user_model().objects.create_user(
            username="profesora.panel",
            password="secret123",
        )
        self.client.force_login(self.professor)

        self.student_one = Student.objects.create(
            name="Maria Perez",
            code="2026201",
            program="Derecho",
            academic_load=18,
        )
        self.student_two = Student.objects.create(
            name="Carlos Rojas",
            code="2026202",
            program="Derecho",
            academic_load=16,
        )

        self.case_one = Case.objects.create(
            code="CJ-2026-184",
            title="Division de bienes de sociedad conyugal",
            description="Caso civil de alta prioridad.",
            legal_area="Civil",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=5),
            is_active=True,
            student=self.student_one,
            professor=self.professor,
        )
        self.case_two = Case.objects.create(
            code="LAB-115",
            title="Despido sin justa causa",
            description="Caso laboral en espera.",
            legal_area="Laboral",
            status=Case.Status.PENDING,
            priority=Case.Priority.MEDIUM,
            due_date=timezone.localdate() + timedelta(days=9),
            is_active=True,
            student=self.student_two,
            professor=self.professor,
        )
        self.other_case = Case.objects.create(
            code="CIV-404",
            title="Caso que no debe salir",
            description="Pertenece a otro profesor.",
            legal_area="Civil",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=2),
            is_active=True,
            student=self.student_two,
            professor=self.other_professor,
        )

    def test_professor_dashboard_view_renders_active_cases_for_the_logged_professor(self):
        response = self.client.get(reverse("tasks:professor_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "academic/professor_dashboard.html")
        self.assertContains(response, "Casos en seguimiento")
        self.assertContains(response, self.case_one.code)
        self.assertContains(response, self.case_two.code)
        self.assertContains(response, self.student_one.name)
        self.assertNotContains(response, self.other_case.code)

    def test_professor_dashboard_view_filters_cases_by_student_name(self):
        response = self.client.get(
            reverse("tasks:professor_dashboard"),
            {"search": "Maria"},
        )

        self.assertContains(response, self.case_one.code)
        self.assertNotContains(response, self.case_two.code)

    def test_professor_dashboard_view_filters_cases_by_priority(self):
        response = self.client.get(
            reverse("tasks:professor_dashboard"),
            {"priority": Case.Priority.HIGH},
        )

        self.assertContains(response, self.case_one.code)
        self.assertNotContains(response, self.case_two.code)

    def test_professor_dashboard_view_exposes_navigation_to_case_detail(self):
        response = self.client.get(reverse("tasks:professor_dashboard"))

        self.assertContains(
            response,
            reverse("tasks:case_detail", args=[self.case_one.code]),
        )

    def test_professor_dashboard_view_exposes_menu_links(self):
        response = self.client.get(reverse("tasks:professor_dashboard"))

        self.assertContains(response, "Volver al menu principal")
        self.assertContains(response, reverse("tasks:teacher_dashboard"))
        self.assertContains(response, reverse("tasks:professor_dashboard"))
