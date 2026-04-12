from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tasks.models import Case, CaseHistoryEntry, CaseMetricScore, Student


class AcademicCaseViewsTestCase(TestCase):
    def setUp(self):
        self.professor = get_user_model().objects.create_user(
            username="profesor.views",
            password="secret123",
        )
        self.client.force_login(self.professor)
        self.student = Student.objects.create(
            name="Maria Perez",
            code="2026003",
            program="Derecho",
            academic_load=18,
        )
        self.case = Case.objects.create(
            code="CJ-2026-184",
            title="Division de bienes de sociedad conyugal",
            description="El caso trata de la division de bienes de la sociedad conyugal.",
            legal_area="Civil",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=15),
            student=self.student,
            professor=self.professor,
        )
        self.history_entry = CaseHistoryEntry.objects.create(
            case=self.case,
            entry_type=CaseHistoryEntry.EntryType.ASSIGNMENT,
            description="La tarea fue asignada y sera supervisada por el profesor.",
            author=self.professor,
        )
        self.metric = CaseMetricScore.objects.create(
            case=self.case,
            category=CaseMetricScore.Category.PUBLIC_ATTENTION,
            score=4.3,
            updated_by=self.professor,
        )
        self.warning_metric = CaseMetricScore.objects.create(
            case=self.case,
            category=CaseMetricScore.Category.TIME_MANAGEMENT,
            score=3.7,
            updated_by=self.professor,
        )

    def test_case_detail_view_renders_case_history_page(self):
        response = self.client.get(reverse("tasks:case_detail", args=[self.case.code]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "academic/student_case_history.html")
        self.assertContains(response, self.case.code)
        self.assertContains(response, self.case.title)
        self.assertContains(response, self.history_entry.description)
        self.assertContains(response, "Agregar nuevo evento")
        self.assertContains(response, "/static/tasks/img/icesi-logo.png")
        self.assertContains(response, "metric-form--good")
        self.assertContains(response, "metric-form--warning")
        self.assertContains(response, "Volver al panel academico")
        self.assertContains(response, reverse("tasks:teacher_dashboard"))
        self.assertContains(response, reverse("tasks:professor_dashboard"))

    def test_case_history_create_view_creates_a_new_entry(self):
        response = self.client.post(
            reverse("tasks:case_history_create", args=[self.case.code]),
            {
                "entry_type": CaseHistoryEntry.EntryType.REVIEW,
                "description": "Se agrego un nuevo evento de revision para el caso.",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            CaseHistoryEntry.objects.filter(
                case=self.case,
                entry_type=CaseHistoryEntry.EntryType.REVIEW,
                description="Se agrego un nuevo evento de revision para el caso.",
            ).exists()
        )

    def test_case_history_edit_view_updates_existing_entry(self):
        response = self.client.post(
            reverse("tasks:case_history_edit", args=[self.case.code, self.history_entry.pk]),
            {
                "entry_type": CaseHistoryEntry.EntryType.FEEDBACK,
                "description": "Seguimiento actualizado por el profesor.",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.history_entry.refresh_from_db()
        self.assertEqual(self.history_entry.entry_type, CaseHistoryEntry.EntryType.FEEDBACK)
        self.assertEqual(
            self.history_entry.description,
            "Seguimiento actualizado por el profesor.",
        )

    def test_case_metric_update_view_updates_score(self):
        response = self.client.post(
            reverse("tasks:case_metric_update", args=[self.case.code, self.metric.pk]),
            {"score": "4.8"},
        )

        self.assertEqual(response.status_code, 302)
        self.metric.refresh_from_db()
        self.assertEqual(float(self.metric.score), 4.8)

    def test_case_metric_update_view_returns_json_for_auto_save_requests(self):
        response = self.client.post(
            reverse("tasks:case_metric_update", args=[self.case.code, self.metric.pk]),
            {"score": "3.9"},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["score"], "3.9")
        self.metric.refresh_from_db()
        self.assertEqual(float(self.metric.score), 3.9)
