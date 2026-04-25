"""Services for new case assignment notifications."""

from tasks.models import CaseAssignmentNotification


def _build_assignment_message(academic_case):
    return (
        f"Se te asigno un nuevo caso con codigo {academic_case.code}. "
        f"Asunto: {academic_case.title}. "
        f"Sala juridica: {academic_case.legal_area}."
    )


def _build_reassignment_message(academic_case):
    professor_name = academic_case.professor.get_full_name() or academic_case.professor.username
    return (
        f"El caso {academic_case.code} fue reasignado. "
        f"Estudiante actual: {academic_case.student.name}. "
        f"Profesor responsable: {professor_name}."
    )


def _create_notification(case, recipient, notification_type, title, message):
    if recipient is None:
        return None

    return CaseAssignmentNotification.objects.create(
        case=case,
        recipient=recipient,
        notification_type=notification_type,
        title=title,
        message=message,
    )


def generate_case_assignment_notifications(academic_case, created=False, previous_state=None):
    notifications = []

    if created:
        if academic_case.student.user_id:
            notification = _create_notification(
                academic_case,
                academic_case.student.user,
                CaseAssignmentNotification.NotificationType.ASSIGNED,
                f"Nuevo caso asignado: {academic_case.code}",
                _build_assignment_message(academic_case),
            )
            if notification:
                notifications.append(notification)
        return notifications

    if previous_state is None:
        return notifications

    student_changed = previous_state["student_id"] != academic_case.student_id
    professor_changed = previous_state["professor_id"] != academic_case.professor_id

    if not student_changed and not professor_changed:
        return notifications

    recipients = [academic_case.professor]
    if student_changed and academic_case.student.user_id:
        recipients.append(academic_case.student.user)

    seen_recipient_ids = set()
    for recipient in recipients:
        if recipient.pk in seen_recipient_ids:
            continue
        seen_recipient_ids.add(recipient.pk)
        notification = _create_notification(
            academic_case,
            recipient,
            CaseAssignmentNotification.NotificationType.REASSIGNED,
            f"Caso reasignado: {academic_case.code}",
            _build_reassignment_message(academic_case),
        )
        if notification:
            notifications.append(notification)

    return notifications


def get_new_case_notifications_for_user(user):
    return (
        CaseAssignmentNotification.objects.select_related("case", "case__student")
        .filter(recipient=user, is_new=True)
        .order_by("-created_at", "-id")
    )


def get_dashboard_case_notification_cards(user, limit=3):
    cards = []
    notifications = get_new_case_notifications_for_user(user)[:limit]

    for notification in notifications:
        color = "#4ec67d"
        if notification.notification_type == CaseAssignmentNotification.NotificationType.REASSIGNED:
            color = "#5b57ec"

        cards.append(
            {
                "title": notification.title,
                "description": notification.message,
                "color": color,
            }
        )

    return cards
