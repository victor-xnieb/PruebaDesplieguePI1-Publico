from tasks.models import Case


def get_student_case_panel_context(student):
    cases = (
        Case.objects.select_related("student", "professor")
        .filter(student=student, is_active=True)
        .order_by("due_date", "code")
    )

    return {
        "cases": list(cases),
        "dashboard_title": "Mis casos",
    }