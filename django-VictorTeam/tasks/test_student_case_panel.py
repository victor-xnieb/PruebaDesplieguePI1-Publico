from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tasks.models import Case, CaseHistoryEntry, CaseMetricScore, Student, UserRole

User = get_user_model()


def _make_student_user(username, password="secret123"):
    user = User.objects.create_user(username=username, password=password)
    UserRole.objects.create(user=user, role=UserRole.STUDENT)
    student = Student.objects.create(
        name=username.replace(".", " ").title(),
        code=f"CODE-{username[:8].upper()}",
        program="Law",
        academic_load=18,
        user=user,
    )
    return user, student


def _make_professor(username="professor.test"):
    user = User.objects.create_user(username=username, password="secret123")
    UserRole.objects.create(user=user, role=UserRole.TEACHER)
    return user


def _make_case(code, student, professor, status=Case.Status.IN_PROGRESS, days_ahead=10):
    return Case.objects.create(
        code=code,
        title=f"Case {code}",
        description="Test description.",
        legal_area="Civil",
        status=status,
        priority=Case.Priority.MEDIUM,
        due_date=timezone.localdate() + timedelta(days=days_ahead),
        is_active=True,
        student=student,
        professor=professor,
    )


class StudentCasePanelServiceTests(TestCase):

    def setUp(self):
        self.professor = _make_professor("prof.service")
        _, self.student = _make_student_user("serv.student")

    def test_returns_only_student_cases(self):
        from tasks.services.student_case_panel_service import get_student_case_panel_context

        _, other_student = _make_student_user("other.student")
        case_own = _make_case("OWN-001", self.student, self.professor)
        _make_case("OTH-001", other_student, self.professor)

        context = get_student_case_panel_context(self.student)

        self.assertEqual(len(context["cases"]), 1)
        self.assertEqual(context["cases"][0].code, case_own.code)

    def test_excludes_inactive_cases(self):
        from tasks.services.student_case_panel_service import get_student_case_panel_context

        Case.objects.create(
            code="INACT-001",
            title="Inactive case",
            description="Archived.",
            legal_area="Civil",
            status=Case.Status.CLOSED,
            priority=Case.Priority.LOW,
            due_date=timezone.localdate() - timedelta(days=5),
            is_active=False,
            student=self.student,
            professor=self.professor,
        )

        context = get_student_case_panel_context(self.student)

        self.assertEqual(context["cases"], [])

    def test_returns_empty_list_when_no_cases(self):
        from tasks.services.student_case_panel_service import get_student_case_panel_context

        context = get_student_case_panel_context(self.student)

        self.assertEqual(context["cases"], [])

    def test_cases_ordered_by_due_date(self):
        from tasks.services.student_case_panel_service import get_student_case_panel_context

        case_late  = _make_case("ORD-002", self.student, self.professor, days_ahead=20)
        case_early = _make_case("ORD-001", self.student, self.professor, days_ahead=3)

        context = get_student_case_panel_context(self.student)

        codes = [c.code for c in context["cases"]]
        self.assertEqual(codes, [case_early.code, case_late.code])

    def test_context_title_is_correct(self):
        from tasks.services.student_case_panel_service import get_student_case_panel_context

        context = get_student_case_panel_context(self.student)

        self.assertEqual(context["dashboard_title"], "Mis casos")


class StudentCasePanelViewTests(TestCase):

    def setUp(self):
        self.professor = _make_professor()
        self.url = reverse("tasks:student_case_panel")

    def test_redirects_to_login_if_not_authenticated(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("tasks:role_selection"), response["Location"])

    def test_returns_403_if_user_is_professor(self):
        self.client.force_login(self.professor)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 403)

    def test_shows_permission_message_if_user_is_professor(self):
        self.client.force_login(self.professor)
        response = self.client.get(self.url)
        self.assertContains(response, "No tienes permisos suficientes", status_code=403)

    def test_panel_returns_200_for_authenticated_student(self):
        user, _ = _make_student_user("estud.ok")
        self.client.force_login(user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_panel_shows_case_code(self):
        user, student = _make_student_user("ana.torres")
        case = _make_case("CIV-001", student, self.professor)
        self.client.force_login(user)
        response = self.client.get(self.url)
        self.assertContains(response, case.code)

    def test_panel_shows_case_title(self):
        user, student = _make_student_user("ana.torres2")
        case = _make_case("CIV-002", student, self.professor)
        self.client.force_login(user)
        response = self.client.get(self.url)
        self.assertContains(response, case.title)

    def test_panel_shows_case_status(self):
        user, student = _make_student_user("luis.mora")
        _make_case("CIV-003", student, self.professor, status=Case.Status.PENDING)
        self.client.force_login(user)
        response = self.client.get(self.url)
        self.assertContains(response, "Pendiente")

    def test_panel_shows_legal_area(self):
        user, student = _make_student_user("sofia.vega")
        _make_case("CIV-004", student, self.professor)
        self.client.force_login(user)
        response = self.client.get(self.url)
        self.assertContains(response, "Civil")

    def test_panel_shows_due_date(self):
        user, student = _make_student_user("jorge.paz")
        case = _make_case("CIV-005", student, self.professor, days_ahead=15)
        self.client.force_login(user)
        response = self.client.get(self.url)
        self.assertContains(response, case.due_date.strftime("%d/%m/%Y"))

    def test_panel_does_not_show_other_students_cases(self):
        user_a, _ = _make_student_user("pedro.ruiz")
        _, student_b = _make_student_user("clara.diaz")
        _make_case("CIV-010", student_b, self.professor)
        self.client.force_login(user_a)
        response = self.client.get(self.url)
        self.assertNotContains(response, "CIV-010")

    def test_panel_does_not_show_inactive_cases(self):
        user, student = _make_student_user("mario.reyes")
        Case.objects.create(
            code="CIV-099",
            title="Inactive case",
            description="Archived.",
            legal_area="Civil",
            status=Case.Status.CLOSED,
            priority=Case.Priority.LOW,
            due_date=timezone.localdate() - timedelta(days=30),
            is_active=False,
            student=student,
            professor=self.professor,
        )
        self.client.force_login(user)
        response = self.client.get(self.url)
        self.assertNotContains(response, "CIV-099")

    def test_uses_correct_template(self):
        user, _ = _make_student_user("template.check")
        self.client.force_login(user)
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, "academic/student_case_panel.html")

    def test_context_includes_panel_title(self):
        user, _ = _make_student_user("titulo.check")
        self.client.force_login(user)
        response = self.client.get(self.url)
        self.assertEqual(response.context["dashboard_title"], "Mis casos")

    def test_panel_shows_empty_message_when_no_cases(self):
        user, _ = _make_student_user("nuevo.alumno")
        self.client.force_login(user)
        response = self.client.get(self.url)
        self.assertContains(response, "No tienes casos registrados")

    def test_context_cases_empty_when_no_cases(self):
        user, _ = _make_student_user("sin.casos")
        self.client.force_login(user)
        response = self.client.get(self.url)
        self.assertQuerySetEqual(response.context["cases"], [])


class StudentCaseDetailAccessTests(TestCase):

    def setUp(self):
        self.professor = _make_professor("prof.detail")
        self.user_a, self.student_a = _make_student_user("estud.a")
        self.user_b, self.student_b = _make_student_user("estud.b")
        self.case_a = _make_case("FAM-001", self.student_a, self.professor)
        self.case_b = _make_case("LAB-002", self.student_b, self.professor)

    def _url(self, code):
        return reverse("tasks:case_detail", kwargs={"case_code": code})

    def test_student_can_access_own_case_detail(self):
        self.client.force_login(self.user_a)
        response = self.client.get(self._url(self.case_a.code))
        self.assertEqual(response.status_code, 200)

    def test_detail_contains_own_case_code(self):
        self.client.force_login(self.user_a)
        response = self.client.get(self._url(self.case_a.code))
        self.assertContains(response, self.case_a.code)

    def test_student_detail_uses_student_shell_and_hides_reassignment_action(self):
        self.client.force_login(self.user_a)
        response = self.client.get(self._url(self.case_a.code))
        self.assertContains(response, "Estudiante")
        self.assertContains(response, reverse("tasks:student_case_panel"))
        self.assertNotContains(response, "Reasignar caso")
        self.assertNotContains(response, reverse("tasks:case_reassignment", args=[self.case_a.code]))

    def test_student_receives_403_when_accessing_another_students_case(self):
        self.client.force_login(self.user_a)
        response = self.client.get(self._url(self.case_b.code))
        self.assertEqual(response.status_code, 403)

    def test_403_response_shows_permission_message(self):
        self.client.force_login(self.user_a)
        response = self.client.get(self._url(self.case_b.code))
        self.assertContains(response, "No tienes permisos suficientes", status_code=403)

    def test_403_response_does_not_expose_other_case_data(self):
        self.client.force_login(self.user_a)
        response = self.client.get(self._url(self.case_b.code))
        self.assertNotContains(response, self.case_b.title, status_code=403)

    def test_professor_can_access_any_case(self):
        self.client.force_login(self.professor)
        response = self.client.get(self._url(self.case_a.code))
        self.assertEqual(response.status_code, 200)

    def test_student_cannot_create_case_history_entries(self):
        self.client.force_login(self.user_a)
        response = self.client.post(
            reverse("tasks:case_history_create", args=[self.case_a.code]),
            {
                "entry_type": CaseHistoryEntry.EntryType.PROGRESS,
                "description": "Intento no autorizado.",
            },
        )
        self.assertEqual(response.status_code, 403)
        self.assertFalse(
            CaseHistoryEntry.objects.filter(
                case=self.case_a,
                description="Intento no autorizado.",
            ).exists()
        )

    def test_student_cannot_edit_case_metric_scores(self):
        metric = CaseMetricScore.objects.create(
            case=self.case_a,
            category=CaseMetricScore.Category.PUBLIC_ATTENTION,
            score=4.0,
            updated_by=self.professor,
        )
        self.client.force_login(self.user_a)
        response = self.client.post(
            reverse("tasks:case_metric_update", args=[self.case_a.code, metric.pk]),
            {"score": "2.0"},
        )
        self.assertEqual(response.status_code, 403)
        metric.refresh_from_db()
        self.assertEqual(float(metric.score), 4.0)

    def test_redirects_to_login_if_not_authenticated(self):
        response = self.client.get(self._url(self.case_a.code))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("tasks:role_selection"), response["Location"])
