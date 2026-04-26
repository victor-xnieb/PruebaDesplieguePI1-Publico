from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tasks.models import Case, CaseHistoryEntry, Student, UserRole
from tasks.services.case_reassignment_service import (
    get_case_reassignment_context,
    reassign_case,
)

User = get_user_model()


def _make_professor(username="professor.test"):
    user = User.objects.create_user(username=username, password="secret123")
    UserRole.objects.create(user=user, role=UserRole.TEACHER)
    return user


def _make_student(username, name, active_cases=0):
    user = User.objects.create_user(username=username, password="secret123")
    UserRole.objects.create(user=user, role=UserRole.STUDENT)
    student = Student.objects.create(
        name=name,
        code=f"CODE-{username.replace('.', '-').upper()}",
        program="Law",
        academic_load=18,
        user=user,
    )
    return user, student


def _make_case(code, student, professor, days_ahead=10):
    return Case.objects.create(
        code=code,
        title=f"Case {code}",
        description="Test description.",
        legal_area="Civil",
        status=Case.Status.IN_PROGRESS,
        priority=Case.Priority.MEDIUM,
        due_date=timezone.localdate() + timedelta(days=days_ahead),
        is_active=True,
        student=student,
        professor=professor,
    )


class CaseReassignmentServiceTests(TestCase):

    def setUp(self):
        self.professor = _make_professor()
        _, self.student_a = _make_student("student.a", "Ana Torres")
        _, self.student_b = _make_student("student.b", "Carlos Ruiz")
        self.case = _make_case("CIV-001", self.student_a, self.professor)

    def test_reassign_case_changes_student(self):
        reassign_case(
            case_code="CIV-001",
            new_student_id=self.student_b.pk,
            reason="Academic overload",
            author=self.professor,
        )
        self.case.refresh_from_db()
        self.assertEqual(self.case.student, self.student_b)

    def test_reassign_case_creates_history_entry(self):
        reassign_case(
            case_code="CIV-001",
            new_student_id=self.student_b.pk,
            reason="Academic overload",
            author=self.professor,
        )
        entry = CaseHistoryEntry.objects.filter(
            case=self.case,
            entry_type=CaseHistoryEntry.EntryType.ASSIGNMENT,
        ).first()
        self.assertIsNotNone(entry)
        self.assertIn("Academic overload", entry.description)

    def test_reassign_case_records_previous_student_in_history(self):
        reassign_case(
            case_code="CIV-001",
            new_student_id=self.student_b.pk,
            reason="Error in assignment",
            author=self.professor,
        )
        entry = CaseHistoryEntry.objects.filter(case=self.case).first()
        self.assertIn("Ana Torres", entry.description)
        self.assertIn("Carlos Ruiz", entry.description)

    def test_reassign_raises_validation_error_if_reason_is_empty(self):
        with self.assertRaises(ValidationError):
            reassign_case(
                case_code="CIV-001",
                new_student_id=self.student_b.pk,
                reason="",
                author=self.professor,
            )

    def test_reassign_raises_validation_error_if_reason_is_blank(self):
        with self.assertRaises(ValidationError):
            reassign_case(
                case_code="CIV-001",
                new_student_id=self.student_b.pk,
                reason="   ",
                author=self.professor,
            )

    def test_reassign_raises_error_if_same_student(self):
        with self.assertRaises(ValidationError):
            reassign_case(
                case_code="CIV-001",
                new_student_id=self.student_a.pk,
                reason="Test",
                author=self.professor,
            )

    def test_reassign_raises_error_if_student_exceeds_max_cases(self):
        for i in range(5):
            _, extra_student = _make_student(f"extra.{i}", f"Extra {i}")
            _make_case(f"EXTRA-{i}", self.student_b, self.professor)

        with self.assertRaises(ValidationError):
            reassign_case(
                case_code="CIV-001",
                new_student_id=self.student_b.pk,
                reason="Test",
                author=self.professor,
            )

    def test_get_case_reassignment_context_excludes_current_student(self):
        context = get_case_reassignment_context("CIV-001")
        student_ids = [item["student"].pk for item in context["students_with_load"]]
        self.assertNotIn(self.student_a.pk, student_ids)

    def test_get_case_reassignment_context_includes_other_students(self):
        context = get_case_reassignment_context("CIV-001")
        student_ids = [item["student"].pk for item in context["students_with_load"]]
        self.assertIn(self.student_b.pk, student_ids)

    def test_get_case_reassignment_context_marks_available_student(self):
        context = get_case_reassignment_context("CIV-001")
        item = next(i for i in context["students_with_load"] if i["student"].pk == self.student_b.pk)
        self.assertTrue(item["is_available"])

    def test_get_case_reassignment_context_marks_overloaded_student(self):
        for i in range(5):
            _make_case(f"LOAD-{i}", self.student_b, self.professor)
        context = get_case_reassignment_context("CIV-001")
        item = next(i for i in context["students_with_load"] if i["student"].pk == self.student_b.pk)
        self.assertFalse(item["is_available"])


class CaseReassignmentViewTests(TestCase):

    def setUp(self):
        self.professor = _make_professor()
        self.student_user, self.student_a = _make_student("student.a", "Ana Torres")
        _, self.student_b = _make_student("student.b", "Carlos Ruiz")
        self.case = _make_case("CIV-001", self.student_a, self.professor)
        self.url = reverse("tasks:case_reassignment", kwargs={"case_code": "CIV-001"})

    def test_redirects_to_login_if_not_authenticated(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("tasks:role_selection"), response["Location"])

    def test_returns_403_if_user_is_student(self):
        self.client.force_login(self.student_user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 403)

    def test_shows_permission_error_if_user_is_student(self):
        self.client.force_login(self.student_user)
        response = self.client.get(self.url)
        self.assertContains(response, "No tienes permisos suficientes", status_code=403)

    def test_professor_can_access_reassignment_view(self):
        self.client.force_login(self.professor)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_view_shows_case_info(self):
        self.client.force_login(self.professor)
        response = self.client.get(self.url)
        self.assertContains(response, self.case.code)
        self.assertContains(response, self.case.title)

    def test_view_shows_available_students(self):
        self.client.force_login(self.professor)
        response = self.client.get(self.url)
        self.assertContains(response, self.student_b.name)

    def test_view_does_not_show_current_student_as_option(self):
        self.client.force_login(self.professor)
        response = self.client.get(self.url)
        content = response.content.decode()
        # student_a is current — should not appear as a radio option
        self.assertNotIn(f'value="{self.student_a.pk}"', content)

    def test_post_reassigns_case_and_redirects(self):
        self.client.force_login(self.professor)
        response = self.client.post(self.url, {
            "student_id": self.student_b.pk,
            "reason": "Academic overload adjustment",
        })
        self.assertRedirects(
            response,
            reverse("tasks:case_detail", kwargs={"case_code": "CIV-001"}),
            fetch_redirect_response=False,
        )
        self.case.refresh_from_db()
        self.assertEqual(self.case.student, self.student_b)

    def test_post_with_empty_reason_returns_error(self):
        self.client.force_login(self.professor)
        response = self.client.post(self.url, {
            "student_id": self.student_b.pk,
            "reason": "",
        })
        self.assertEqual(response.status_code, 422)
        self.assertContains(response, "motivo", status_code=422)

    def test_post_with_no_student_selected_returns_error(self):
        self.client.force_login(self.professor)
        response = self.client.post(self.url, {
            "student_id": "",
            "reason": "Valid reason",
        })
        self.assertEqual(response.status_code, 422)

    def test_post_creates_history_entry(self):
        self.client.force_login(self.professor)
        self.client.post(self.url, {
            "student_id": self.student_b.pk,
            "reason": "Reassignment test",
        })
        entry = CaseHistoryEntry.objects.filter(
            case=self.case,
            entry_type=CaseHistoryEntry.EntryType.ASSIGNMENT,
        ).first()
        self.assertIsNotNone(entry)
        self.assertIn("Reassignment test", entry.description)

    def test_uses_correct_template(self):
        self.client.force_login(self.professor)
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, "academic/case_reassignment.html")