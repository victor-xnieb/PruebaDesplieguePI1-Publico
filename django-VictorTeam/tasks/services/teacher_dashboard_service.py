"""Services for the professor academic dashboard."""

from django.db.models import Q

from tasks.models import Case


def get_professor_dashboard_context(professor, search="", status="", priority=""):
    cases = (
        Case.objects.select_related("student", "professor")
        .filter(professor=professor, is_active=True)
        .order_by("due_date", "code")
    )

    cleaned_search = (search or "").strip()
    cleaned_status = (status or "").strip()
    cleaned_priority = (priority or "").strip()

    if cleaned_search:
        cases = cases.filter(
            Q(code__icontains=cleaned_search)
            | Q(title__icontains=cleaned_search)
            | Q(student__name__icontains=cleaned_search)
        )

    if cleaned_status:
        cases = cases.filter(status=cleaned_status)

    if cleaned_priority:
        cases = cases.filter(priority=cleaned_priority)

    return {
        "cases": list(cases),
        "search": cleaned_search,
        "selected_status": cleaned_status,
        "selected_priority": cleaned_priority,
        "status_choices": Case.Status.choices,
        "priority_choices": Case.Priority.choices,
        "dashboard_title": "Casos en seguimiento",
    }
