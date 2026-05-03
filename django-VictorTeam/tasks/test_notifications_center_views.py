from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tasks.models import Case, CaseAssignmentNotification, Student, UserRole


class NotificationsCenterViewTestCase(TestCase):
    def setUp(self):
        self.professor = get_user_model().objects.create_user(
            username="profesor.centro.notificaciones",
            password="secret123",
            first_name="Diego",
            last_name="Cortes",
        )
        UserRole.objects.create(user=self.professor, role=UserRole.TEACHER)
        self.student_user = get_user_model().objects.create_user(
            username="estudiante.centro.notificaciones",
            password="secret123",
        )
        UserRole.objects.create(user=self.student_user, role=UserRole.STUDENT)
        self.other_student_user = get_user_model().objects.create_user(
            username="otro.estudiante.centro.notificaciones",
            password="secret123",
        )
        UserRole.objects.create(user=self.other_student_user, role=UserRole.STUDENT)
        self.student = Student.objects.create(
            user=self.student_user,
            name="Maria Perez",
            code="2026801",
            program="Derecho",
            academic_load=18,
        )
        self.other_student = Student.objects.create(
            user=self.other_student_user,
            name="Carlos Rojas",
            code="2026802",
            program="Derecho",
            academic_load=16,
        )

    def test_teacher_dashboard_uses_distinct_menu_labels_and_real_alert_feed(self):
        Case.objects.create(
            code="CJ-NF-100",
            title="Caso con plazo proximo",
            description="Caso para probar el feed unificado.",
            legal_area="Civil",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=1),
            student=self.student,
            professor=self.professor,
        )
        self.client.force_login(self.professor)

        response = self.client.get(reverse("tasks:teacher_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Casos asignados")
        self.assertContains(response, "Alertas academicas")
        self.assertContains(response, "Centro de notificaciones")
        self.assertNotContains(response, 'href="#">Notificaciones')
        self.assertContains(response, "Plazo proximo")
        self.assertContains(response, "CJ-NF-100")

    def test_notifications_center_aggregates_assignment_notifications_and_alerts(self):
        reassigned_case = Case.objects.create(
            code="CJ-NF-200",
            title="Reasignacion de caso",
            description="Caso para probar reasignacion.",
            legal_area="Laboral",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.MEDIUM,
            due_date=timezone.localdate() + timedelta(days=6),
            student=self.student,
            professor=self.professor,
        )
        CaseAssignmentNotification.objects.all().delete()
        reassigned_case.student = self.other_student
        reassigned_case.save()

        Case.objects.create(
            code="CJ-NF-201",
            title="Plazo por vencer",
            description="Caso para probar alertas.",
            legal_area="Civil",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=2),
            student=self.other_student,
            professor=self.professor,
        )
        self.client.force_login(self.professor)

        response = self.client.get(reverse("tasks:notifications_center"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Centro de notificaciones")
        self.assertContains(response, "Caso reasignado: CJ-NF-200")
        self.assertContains(response, "Plazo proximo: CJ-NF-201")
        self.assertContains(response, reverse("tasks:case_assignment_notifications"))
        self.assertContains(response, reverse("tasks:academic_alerts"))

    def test_notifications_center_filters_by_notification_source(self):
        reassigned_case = Case.objects.create(
            code="CJ-NF-300",
            title="Filtro de reasignacion",
            description="Caso para probar filtros.",
            legal_area="Laboral",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.MEDIUM,
            due_date=timezone.localdate() + timedelta(days=5),
            student=self.student,
            professor=self.professor,
        )
        CaseAssignmentNotification.objects.all().delete()
        reassigned_case.student = self.other_student
        reassigned_case.save()

        Case.objects.create(
            code="CJ-NF-301",
            title="Filtro de alertas",
            description="Caso para probar filtros.",
            legal_area="Civil",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=1),
            student=self.other_student,
            professor=self.professor,
        )
        self.client.force_login(self.professor)

        assignment_response = self.client.get(
            reverse("tasks:notifications_center"),
            {"filter": "assignments"},
        )
        self.assertContains(assignment_response, "Caso reasignado: CJ-NF-300")
        self.assertNotContains(assignment_response, "Plazo proximo: CJ-NF-301")

        alert_response = self.client.get(
            reverse("tasks:notifications_center"),
            {"filter": "alerts"},
        )
        self.assertContains(alert_response, "Plazo proximo: CJ-NF-301")
        self.assertNotContains(alert_response, "Caso reasignado: CJ-NF-300")

    def test_notification_detail_renders_real_notification_context(self):
        reassigned_case = Case.objects.create(
            code="CJ-NF-400",
            title="Detalle de notificacion",
            description="Caso para probar detalle.",
            legal_area="Familia",
            status=Case.Status.IN_PROGRESS,
            priority=Case.Priority.HIGH,
            due_date=timezone.localdate() + timedelta(days=4),
            student=self.student,
            professor=self.professor,
        )
        CaseAssignmentNotification.objects.all().delete()
        reassigned_case.student = self.other_student
        reassigned_case.save()
        notification = CaseAssignmentNotification.objects.get(recipient=self.professor)
        self.client.force_login(self.professor)

        response = self.client.get(
            reverse("tasks:notification_detail", args=[f"assignment-{notification.pk}"])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reassigned_case.code)
        self.assertContains(response, "Caso reasignado")
        self.assertContains(
            response,
            reverse("tasks:case_detail", args=[reassigned_case.code]),
        )
