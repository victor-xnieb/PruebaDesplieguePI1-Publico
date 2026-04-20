"""Services for academic deadline alerts."""

from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from tasks.models import AcademicAlert, Case


def _case_recipients(academic_case):
    recipients = [academic_case.professor]
    if academic_case.student.user_id:
        recipients.append(academic_case.student.user)
    return recipients


def _alert_payload(academic_case, today, upcoming_window_days):
    if academic_case.due_date < today:
        overdue_days = (today - academic_case.due_date).days
        return {
            "alert_type": AcademicAlert.AlertType.OVERDUE_DEADLINE,
            "attention_level": AcademicAlert.AttentionLevel.CRITICAL,
            "title": f"Plazo vencido: {academic_case.code}",
            "message": (
                f"El caso {academic_case.code} tiene el plazo vencido desde hace "
                f"{overdue_days} dia{'s' if overdue_days != 1 else ''}. "
                "Revisa el seguimiento academico para evitar retrasos."
            ),
        }

    limit_date = today + timedelta(days=upcoming_window_days)
    if today <= academic_case.due_date <= limit_date:
        days_left = (academic_case.due_date - today).days
        return {
            "alert_type": AcademicAlert.AlertType.UPCOMING_DEADLINE,
            "attention_level": AcademicAlert.AttentionLevel.WARNING,
            "title": f"Plazo proximo: {academic_case.code}",
            "message": (
                f"El caso {academic_case.code} tiene fecha limite en "
                f"{days_left} dia{'s' if days_left != 1 else ''}. "
                "Haz seguimiento oportuno a las actividades pendientes."
            ),
        }

    return None


def _active_deadline_cases():
    return (
        Case.objects.select_related("student", "student__user", "professor")
        .filter(is_active=True)
        .exclude(status=Case.Status.CLOSED)
    )


@transaction.atomic
def validate_deadline_alerts(today=None, upcoming_window_days=3):
    today = today or timezone.localdate()
    created_alerts = []
    active_alert_keys = set()

    for academic_case in _active_deadline_cases():
        payload = _alert_payload(academic_case, today, upcoming_window_days)
        if payload is None:
            continue

        for recipient in _case_recipients(academic_case):
            alert, created = AcademicAlert.objects.update_or_create(
                case=academic_case,
                recipient=recipient,
                alert_type=payload["alert_type"],
                defaults={
                    "attention_level": payload["attention_level"],
                    "title": payload["title"],
                    "message": payload["message"],
                    "due_date_snapshot": academic_case.due_date,
                    "is_active": True,
                },
            )
            active_alert_keys.add((academic_case.pk, recipient.pk, payload["alert_type"]))
            if created:
                created_alerts.append(alert)

    stale_alerts = AcademicAlert.objects.filter(
        alert_type__in=[
            AcademicAlert.AlertType.UPCOMING_DEADLINE,
            AcademicAlert.AlertType.OVERDUE_DEADLINE,
        ],
        is_active=True,
    )
    for alert in stale_alerts:
        alert_key = (alert.case_id, alert.recipient_id, alert.alert_type)
        if alert_key not in active_alert_keys:
            alert.is_active = False
            alert.save(update_fields=["is_active", "updated_at"])

    return created_alerts


def get_active_alerts_for_user(user):
    return (
        AcademicAlert.objects.select_related("case", "case__student", "recipient")
        .filter(recipient=user, is_active=True)
        .order_by("attention_level", "due_date_snapshot", "-created_at")
    )
