"""Services for academic case communication."""

from django.shortcuts import get_object_or_404

from tasks.models import Case


def user_can_access_case_communication(user, academic_case):
    if not user.is_authenticated:
        return False

    if academic_case.professor_id == user.id:
        return True

    student_profile = getattr(user, "student_profile", None)
    return student_profile is not None and academic_case.student_id == student_profile.id


def user_can_manage_academic_comment(user, academic_comment):
    return user.is_authenticated and academic_comment.author_id == user.id


def get_case_communication_context(case_code, user):
    academic_case = get_object_or_404(
        Case.objects.select_related("student", "professor", "student__user").prefetch_related(
            "academic_comments__author__role_profile"
        ),
        code=case_code,
    )

    communication_comments = list(
        academic_case.academic_comments.select_related("author", "author__role_profile")
    )
    has_permission = user_can_access_case_communication(user, academic_case)

    return {
        "case": academic_case,
        "communication_comments": communication_comments,
        "has_communication_comments": bool(communication_comments),
        "communication_count": len(communication_comments),
        "communication_forbidden": not has_permission,
        "page_title": "Comunicacion academica",
        "communication_description": (
            "Observaciones, sugerencias y comentarios asociados al seguimiento"
            " academico del caso."
        ),
    }
