from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from tasks.models import Case, CaseMetricScore, Student
from tasks.services.student_metrics_service import get_student_metrics_context


class StudentMetricsServiceTestCase(TestCase):
    def setUp(self):
        self.professor = get_user_model().objects.create_user(
            username="profesor.metricas",
            password="secret123",
        )
        self.student_user = get_user_model().objects.create_user(
            username="estudiante.metricas",
            password="secret123",
        )
        self.other_user = get_user_model().objects.create_user(
            username="otro.estudiante",
            password="secret123",
        )
        self.student = Student.objects.create(
            user=self.student_user,
            name="Laura Garcia",
            code="2026010",
            program="Derecho",
            academic_load=16,
        )
        self.other_student = Student.objects.create(
            user=self.other_user,
            name="Carlos Rojas",
            code="2026011",
            program="Derecho",
            academic_load=15,
        )

        now = timezone.now()
        self.closed_case = Case.objects.create(
            code="CIV-100",
            title="Contrato de arrendamiento",
            description="Caso civil cerrado.",
            legal_area="Civil",
            status=Case.Status.CLOSED,
            priority=Case.Priority.MEDIUM,
            due_date=timezone.localdate() - timedelta(days=1),
            student=self.student,
            professor=self.professor,
        )
        Case.objects.filter(pk=self.closed_case.pk).update(
            created_at=now - timedelta(days=6),
            updated_at=now - timedelta(days=2),
        )
        self.closed_case.refresh_from_db()

        self.active_case = Case.objects.create(
            code="LAB-101",
            title="Despido sin justa causa",
            description="Caso laboral en proceso.",
            legal_area="Laboral",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=8),
            student=self.student,
            professor=self.professor,
        )
        Case.objects.filter(pk=self.active_case.pk).update(
            created_at=now - timedelta(days=1),
            updated_at=now - timedelta(hours=3),
        )
        self.active_case.refresh_from_db()

        self.other_case = Case.objects.create(
            code="FAM-999",
            title="Caso de otro estudiante",
            description="No debe contarse en las metricas.",
            legal_area="Familiar",
            status=Case.Status.CLOSED,
            priority=Case.Priority.LOW,
            due_date=timezone.localdate(),
            student=self.other_student,
            professor=self.professor,
        )

        CaseMetricScore.objects.create(
            case=self.closed_case,
            category=CaseMetricScore.Category.PUBLIC_ATTENTION,
            score=4.5,
            updated_by=self.professor,
        )
        CaseMetricScore.objects.create(
            case=self.active_case,
            category=CaseMetricScore.Category.TIME_MANAGEMENT,
            score=3.5,
            updated_by=self.professor,
        )
        CaseMetricScore.objects.create(
            case=self.other_case,
            category=CaseMetricScore.Category.PUBLIC_ATTENTION,
            score=1.0,
            updated_by=self.professor,
        )

    def test_context_counts_only_cases_for_the_requested_student(self):
        context = get_student_metrics_context(self.student)

        self.assertTrue(context["has_records"])
        self.assertEqual(context["assigned_cases_count"], 2)
        self.assertEqual(context["closed_cases_count"], 1)
        self.assertEqual(context["progress_percentage"], 50)
        self.assertEqual(context["average_attention_days"], 4.0)
        self.assertEqual(context["average_score_display"], "4.0")
        self.assertEqual({case.pk for case in context["cases"]}, {self.closed_case.pk, self.active_case.pk})

    def test_context_filters_cases_by_created_date_range(self):
        start_date = (timezone.localdate() - timedelta(days=2)).isoformat()

        context = get_student_metrics_context(self.student, start_date=start_date)

        self.assertEqual(context["assigned_cases_count"], 1)
        self.assertEqual(context["cases"][0].pk, self.active_case.pk)

    def test_context_filters_cases_by_legal_area(self):
        context = get_student_metrics_context(self.student, legal_area="Civil")

        self.assertEqual(context["assigned_cases_count"], 1)
        self.assertEqual(context["closed_cases_count"], 1)
        self.assertEqual(context["cases"][0].pk, self.closed_case.pk)

    def test_context_reports_no_records_without_fake_statistics(self):
        future_date = (timezone.localdate() + timedelta(days=30)).isoformat()

        context = get_student_metrics_context(self.student, start_date=future_date)

        self.assertFalse(context["has_records"])
        self.assertEqual(context["assigned_cases_count"], 0)
        self.assertEqual(context["closed_cases_count"], 0)
        self.assertIsNone(context["average_attention_days"])
        self.assertEqual(context["average_attention_display"], "Sin datos disponibles")
        self.assertEqual(context["average_score_display"], "Sin datos disponibles")
