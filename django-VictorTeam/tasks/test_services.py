from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from tasks.models import Case, CaseHistoryEntry, CaseMetricScore, Student
from tasks.services.academic_history_service import get_case_detail_context


class AcademicHistoryServiceTestCase(TestCase):
    def setUp(self):
        self.professor = get_user_model().objects.create_user(
            username="profesor.service",
            password="secret123",
        )
        self.student = Student.objects.create(
            name="Carlos Rojas",
            code="2026002",
            program="Derecho",
            academic_load=15,
        )
        self.case = Case.objects.create(
            code="CJ-2026-200",
            title="Conciliacion extrajudicial",
            description="Caso en seguimiento academico.",
            legal_area="Civil",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.MEDIUM,
            due_date=timezone.localdate() + timedelta(days=7),
            student=self.student,
            professor=self.professor,
        )
        self.older_entry = CaseHistoryEntry.objects.create(
            case=self.case,
            entry_type=CaseHistoryEntry.EntryType.ASSIGNMENT,
            description="La tarea fue asignada al estudiante.",
            author=self.professor,
        )
        self.newer_entry = CaseHistoryEntry.objects.create(
            case=self.case,
            entry_type=CaseHistoryEntry.EntryType.PROGRESS,
            description="Se reunieron las evidencias iniciales.",
            author=self.professor,
        )
        CaseHistoryEntry.objects.filter(pk=self.older_entry.pk).update(
            created_at=timezone.now() - timedelta(days=4)
        )
        CaseHistoryEntry.objects.filter(pk=self.newer_entry.pk).update(
            created_at=timezone.now() - timedelta(days=1)
        )
        self.metric = CaseMetricScore.objects.create(
            case=self.case,
            category=CaseMetricScore.Category.PUBLIC_ATTENTION,
            score=4.6,
            updated_by=self.professor,
        )

    def test_get_case_detail_context_returns_case_history_and_metrics(self):
        context = get_case_detail_context(self.case.code)

        self.assertEqual(context["case"], self.case)
        self.assertEqual(
            [entry.pk for entry in context["history_entries"]],
            [self.newer_entry.pk, self.older_entry.pk],
        )
        self.assertEqual(
            context["metrics_by_category"][CaseMetricScore.Category.PUBLIC_ATTENTION].pk,
            self.metric.pk,
        )
