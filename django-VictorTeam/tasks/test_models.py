from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase
from django.utils import timezone

from tasks.models import AcademicComment, Case, CaseHistoryEntry, CaseMetricScore, Student


class AcademicModelsTestCase(TestCase):
    def setUp(self):
        self.professor = get_user_model().objects.create_user(
            username="profesor.hu9",
            password="secret123",
        )
        self.student = Student.objects.create(
            name="Laura Garcia",
            code="2026001",
            program="Derecho",
            academic_load=16,
        )
        self.case = Case.objects.create(
            code="CJ-2026-184",
            title="Division de bienes de sociedad conyugal",
            description="Seguimiento del caso principal.",
            legal_area="Civil",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=10),
            student=self.student,
            professor=self.professor,
        )

    def test_case_belongs_to_a_single_student_and_professor(self):
        self.assertEqual(self.case.student, self.student)
        self.assertEqual(self.case.professor, self.professor)
        self.assertTrue(self.case.is_active)

    def test_history_entries_are_sorted_from_newest_to_oldest(self):
        older_entry = CaseHistoryEntry.objects.create(
            case=self.case,
            entry_type=CaseHistoryEntry.EntryType.ASSIGNMENT,
            description="La tarea fue asignada al estudiante.",
            author=self.professor,
        )
        newer_entry = CaseHistoryEntry.objects.create(
            case=self.case,
            entry_type=CaseHistoryEntry.EntryType.FEEDBACK,
            description="Se reunieron las evidencias iniciales.",
            author=self.professor,
        )

        CaseHistoryEntry.objects.filter(pk=older_entry.pk).update(
            created_at=timezone.now() - timedelta(days=2)
        )
        CaseHistoryEntry.objects.filter(pk=newer_entry.pk).update(
            created_at=timezone.now() - timedelta(days=1)
        )

        history_entries = list(CaseHistoryEntry.objects.filter(case=self.case))

        self.assertEqual(history_entries[0].pk, newer_entry.pk)
        self.assertEqual(history_entries[1].pk, older_entry.pk)

    def test_metric_score_must_be_between_zero_and_five(self):
        metric = CaseMetricScore(
            case=self.case,
            category=CaseMetricScore.Category.PUBLIC_ATTENTION,
            score=5.5,
            updated_by=self.professor,
        )

        with self.assertRaises(ValidationError):
            metric.full_clean()

    def test_metric_category_must_be_unique_per_case(self):
        CaseMetricScore.objects.create(
            case=self.case,
            category=CaseMetricScore.Category.PUBLIC_ATTENTION,
            score=4.6,
            updated_by=self.professor,
        )

        with self.assertRaises(IntegrityError):
            CaseMetricScore.objects.create(
                case=self.case,
                category=CaseMetricScore.Category.PUBLIC_ATTENTION,
                score=4.2,
                updated_by=self.professor,
            )

    def test_academic_comments_are_sorted_from_oldest_to_newest(self):
        first_comment = AcademicComment.objects.create(
            case=self.case,
            author=self.professor,
            message="Primer comentario del caso.",
        )
        second_comment = AcademicComment.objects.create(
            case=self.case,
            author=self.professor,
            message="Segundo comentario del caso.",
        )

        AcademicComment.objects.filter(pk=first_comment.pk).update(
            created_at=timezone.now() - timedelta(days=2)
        )
        AcademicComment.objects.filter(pk=second_comment.pk).update(
            created_at=timezone.now() - timedelta(days=1)
        )

        comments = list(AcademicComment.objects.filter(case=self.case))

        self.assertEqual(comments[0].pk, first_comment.pk)
        self.assertEqual(comments[1].pk, second_comment.pk)

    def test_academic_comment_rejects_blank_messages(self):
        comment = AcademicComment(
            case=self.case,
            author=self.professor,
            message="   ",
        )

        with self.assertRaises(ValidationError):
            comment.full_clean()
