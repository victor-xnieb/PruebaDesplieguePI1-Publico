"""Unified notification feed for dashboards and the notifications center."""

from django.urls import reverse
from django.utils import timezone

from tasks.models import AcademicAlert, CaseAssignmentNotification

SOURCE_ASSIGNMENT = "assignment"
SOURCE_ALERT = "alert"

FILTER_ALL = "all"
FILTER_ASSIGNMENTS = "assignments"
FILTER_ALERTS = "alerts"
ALLOWED_FILTERS = {FILTER_ALL, FILTER_ASSIGNMENTS, FILTER_ALERTS}


def build_notification_key(source, object_id):
    return f"{source}-{object_id}"


def _format_timestamp(value):
    return timezone.localtime(value).strftime("%d/%m/%Y %H:%M")


def _assignment_accent(notification):
    if notification.notification_type == CaseAssignmentNotification.NotificationType.REASSIGNED:
        return "warning"
    return "brand"


def _assignment_color(notification):
    if notification.notification_type == CaseAssignmentNotification.NotificationType.REASSIGNED:
        return "#5b57ec"
    return "#4ec67d"


def _build_assignment_item(notification):
    academic_case = notification.case
    notification_key = build_notification_key(SOURCE_ASSIGNMENT, notification.pk)

    return {
        "id": notification_key,
        "source": SOURCE_ASSIGNMENT,
        "category": "Casos asignados",
        "badge": notification.get_notification_type_display(),
        "title": notification.title,
        "description": notification.message,
        "time": _format_timestamp(notification.created_at),
        "accent": _assignment_accent(notification),
        "color": _assignment_color(notification),
        "subject": f"{academic_case.code} | {academic_case.legal_area}",
        "details": (
            f"El caso {academic_case.code} corresponde a {academic_case.title}. "
            f"Actualmente esta asociado al estudiante {academic_case.student.name} "
            f"y tiene fecha limite {academic_case.due_date.strftime('%d/%m/%Y')}."
        ),
        "recommended_action": (
            f"Revisa el detalle del caso {academic_case.code} y valida la distribucion "
            "actual de responsabilidades academicas."
        ),
        "related_case_url": reverse("tasks:case_detail", args=[academic_case.code]),
        "secondary_url": reverse("tasks:case_assignment_notifications"),
        "secondary_label": "Ver notificaciones de asignacion",
        "created_at": notification.created_at,
    }


def _alert_accent(alert):
    if alert.attention_level == AcademicAlert.AttentionLevel.CRITICAL:
        return "high"
    return "warning"


def _alert_color(alert):
    if alert.attention_level == AcademicAlert.AttentionLevel.CRITICAL:
        return "#ff3b3b"
    return "#eadb48"


def _build_alert_item(alert):
    academic_case = alert.case
    notification_key = build_notification_key(SOURCE_ALERT, alert.pk)

    return {
        "id": notification_key,
        "source": SOURCE_ALERT,
        "category": "Alertas academicas",
        "badge": alert.get_alert_type_display(),
        "title": alert.title,
        "description": alert.message,
        "time": _format_timestamp(alert.created_at),
        "accent": _alert_accent(alert),
        "color": _alert_color(alert),
        "subject": f"{academic_case.code} | {academic_case.legal_area}",
        "details": (
            f"El caso {academic_case.code} pertenece al estudiante {academic_case.student.name} "
            f"y su fecha limite registrada es {alert.due_date_snapshot.strftime('%d/%m/%Y')}."
        ),
        "recommended_action": (
            f"Ingresa al detalle del caso {academic_case.code} y confirma si las actividades "
            "pendientes requieren seguimiento adicional."
        ),
        "related_case_url": reverse("tasks:case_detail", args=[academic_case.code]),
        "secondary_url": reverse("tasks:academic_alerts"),
        "secondary_label": "Ver alertas academicas",
        "created_at": alert.created_at,
    }


def get_notification_items_for_user(user):
    assignments = (
        CaseAssignmentNotification.objects.select_related("case", "case__student")
        .filter(recipient=user)
        .order_by("-created_at", "-id")
    )
    alerts = (
        AcademicAlert.objects.select_related("case", "case__student")
        .filter(recipient=user, is_active=True)
        .order_by("-created_at", "-id")
    )

    items = [_build_assignment_item(notification) for notification in assignments]
    items.extend(_build_alert_item(alert) for alert in alerts)
    items.sort(key=lambda item: item["created_at"], reverse=True)
    return items


def get_dashboard_notifications_for_user(user, limit=3):
    return get_notification_items_for_user(user)[:limit]


def filter_notification_items(items, selected_filter):
    if selected_filter == FILTER_ASSIGNMENTS:
        return [item for item in items if item["source"] == SOURCE_ASSIGNMENT]
    if selected_filter == FILTER_ALERTS:
        return [item for item in items if item["source"] == SOURCE_ALERT]
    return items


def build_notification_summary_cards(items):
    total_count = len(items)
    assignments_count = sum(1 for item in items if item["source"] == SOURCE_ASSIGNMENT)
    alerts_count = sum(1 for item in items if item["source"] == SOURCE_ALERT)

    return [
        {"label": "Total recientes", "count": total_count, "tone": "brand"},
        {"label": "Casos asignados", "count": assignments_count, "tone": "warning"},
        {"label": "Alertas academicas", "count": alerts_count, "tone": "high"},
    ]


def get_notification_item_for_user(user, notification_key):
    for item in get_notification_items_for_user(user):
        if item["id"] == notification_key:
            return item
    return None
