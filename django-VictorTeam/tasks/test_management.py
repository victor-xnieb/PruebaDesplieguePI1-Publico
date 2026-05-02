from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase

from tasks.models import Case, CaseAssignmentNotification, CaseHistoryEntry, CaseMetricScore, Student, UserRole
from tasks.models import AcademicAlert, Case, CaseHistoryEntry, CaseMetricScore, Student, UserRole


class SeedAcademicDemoCommandTestCase(TestCase):
    def test_seed_command_creates_demo_academic_data(self):
        output = StringIO()

        call_command("seed_academic_demo", stdout=output)

        professor = get_user_model().objects.get(username="profesor.demo")
        self.assertTrue(professor.is_staff)
        self.assertEqual(professor.role_profile.role, UserRole.TEACHER)
        self.assertTrue(Student.objects.filter(code="2026003").exists())
        self.assertTrue(Case.objects.filter(code="CJ-2026-184").exists())
        self.assertTrue(CaseHistoryEntry.objects.filter(case__code="CJ-2026-184").exists())
        self.assertTrue(CaseMetricScore.objects.filter(case__code="CJ-2026-184").exists())
        self.assertTrue(CaseAssignmentNotification.objects.filter(case__code="CJ-2026-184").exists())
        self.assertTrue(AcademicAlert.objects.filter(case__code="CJ-2026-184").exists())
        self.assertIn("Demo academic data created successfully.", output.getvalue())
        self.assertIn("Case notifications URL: /academic/notifications/", output.getvalue())
        self.assertIn("Academic alerts generated:", output.getvalue())

    def test_seed_command_is_idempotent(self):
        call_command("seed_academic_demo")
        first_count = Case.objects.count()

        call_command("seed_academic_demo")

        self.assertEqual(Case.objects.count(), first_count)
