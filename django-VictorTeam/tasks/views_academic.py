"""Academic case views."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from tasks.models import AcademicComment, Case, CaseHistoryEntry, CaseMetricScore, UserRole
from tasks.services.academic_communication_service import (
    get_case_communication_context,
    user_can_manage_academic_comment,
)
from tasks.services.academic_history_service import get_case_detail_context
from tasks.services.case_assignment_notification_service import (
    get_new_case_notifications_for_user,
)
from tasks.services.academic_alert_service import (
    get_active_alerts_for_user,
    validate_deadline_alerts,
)
from tasks.services.student_metrics_service import get_student_metrics_context
from tasks.services.teacher_dashboard_service import get_professor_dashboard_context
from tasks.services.case_reassignment_service import (get_case_reassignment_context,
    reassign_case,
)
from tasks.services.student_case_panel_service import get_student_case_panel_context


@login_required
def professor_dashboard(request):
    context = get_professor_dashboard_context(
        request.user,
        search=request.GET.get("search", ""),
        status=request.GET.get("status", ""),
        priority=request.GET.get("priority", ""),
    )
    return render(request, "academic/professor_dashboard.html", context)


def _render_student_metrics_forbidden(request):
    return render(
        request,
        "academic/student_metrics.html",
        {
            "dashboard_title": "Metricas academicas",
            "permission_error": (
                "No tienes permisos suficientes para consultar estas metricas academicas."
            ),
            "role_name": "Estudiante",
        },
        status=403,
    )


@login_required(login_url="tasks:role_selection")
def student_academic_metrics(request, student_id=None):
    role_profile = getattr(request.user, "role_profile", None)
    student_profile = getattr(request.user, "student_profile", None)

    if (
        role_profile is None
        or role_profile.role != UserRole.STUDENT
        or student_profile is None
    ):
        return _render_student_metrics_forbidden(request)

    if student_id is not None and student_profile.pk != student_id:
        return _render_student_metrics_forbidden(request)

    context = get_student_metrics_context(
        student_profile,
        start_date=request.GET.get("start_date", ""),
        end_date=request.GET.get("end_date", ""),
        legal_area=request.GET.get("legal_area", ""),
    )
    context["role_name"] = "Estudiante"
    return render(request, "academic/student_metrics.html", context)


@login_required(login_url="tasks:role_selection")
def case_assignment_notifications(request):
    role_profile = getattr(request.user, "role_profile", None)
    role_name = role_profile.get_role_display() if role_profile else "Usuario"
    dashboard_url_name = "tasks:access_success"

    if role_profile:
        if role_profile.role == UserRole.STUDENT:
            dashboard_url_name = "tasks:student_dashboard"
        elif role_profile.role == UserRole.TEACHER:
            dashboard_url_name = "tasks:teacher_dashboard"

    return render(
        request,
        "academic/case_assignment_notifications.html",
        {
            "notifications": list(get_new_case_notifications_for_user(request.user)),
            "dashboard_title": "Notificaciones de casos",
            "role_name": role_name,
            "dashboard_url_name": dashboard_url_name,
        },
    )


@login_required
@login_required(login_url="tasks:role_selection")
def academic_alerts(request):
    role_profile = getattr(request.user, "role_profile", None)
    role_name = role_profile.get_role_display() if role_profile else "Usuario"
    dashboard_url_name = "tasks:access_success"

    if role_profile:
        if role_profile.role == UserRole.STUDENT:
            dashboard_url_name = "tasks:student_dashboard"
        elif role_profile.role == UserRole.TEACHER:
            dashboard_url_name = "tasks:teacher_dashboard"

    validate_deadline_alerts()
    alerts = list(get_active_alerts_for_user(request.user))

    return render(
        request,
        "academic/academic_alerts.html",
        {
            "alerts": alerts,
            "dashboard_title": "Alertas academicas",
            "role_name": role_name,
            "dashboard_url_name": dashboard_url_name,
        },
    )


@login_required(login_url="tasks:role_selection")
def case_detail(request, case_code):
    student_profile = getattr(request.user, "student_profile", None)

    if _user_is_student(request.user):
        if student_profile is None:
            return _render_case_forbidden(request)

        case_belongs_to_student = Case.objects.filter(
            code=case_code,
            student=student_profile,
            is_active=True,
        ).exists()

        if not case_belongs_to_student:
            return _render_case_forbidden(request)

    context = get_case_detail_context(case_code)
    context.update(_get_case_detail_shell_context(request))
    return render(request, "academic/student_case_history.html", context)


def _user_is_teacher(user):
    role_value = getattr(getattr(user, "role_profile", None), "role", None)
    if role_value is None:
        return not hasattr(user, "student_profile")
    return role_value == UserRole.TEACHER


def _user_is_student(user):
    role_value = getattr(getattr(user, "role_profile", None), "role", None)
    if role_value == UserRole.STUDENT:
        return True
    return hasattr(user, "student_profile")


def _get_case_detail_shell_context(request):
    if _user_is_student(request.user):
        return {
            "role_name": "Estudiante",
            "menu_items": [
                {
                    "label": "Menu principal",
                    "href": reverse("tasks:student_dashboard"),
                },
                {
                    "label": "Mis casos",
                    "href": reverse("tasks:student_case_panel"),
                },
                {
                    "label": "Metricas academicas",
                    "href": reverse("tasks:student_academic_metrics"),
                },
                {
                    "label": "Centro de notificaciones",
                    "href": reverse("tasks:notifications_center"),
                },
                {
                    "label": "Cerrar sesion",
                    "href": reverse("tasks:logout"),
                },
            ],
            "back_url": reverse("tasks:student_case_panel"),
            "back_label": "Volver a mis casos",
            "can_manage_case": False,
        }

    if _user_is_teacher(request.user):
        return {
            "role_name": "Profesor",
            "menu_items": [
                {
                    "label": "Menu principal",
                    "href": reverse("tasks:teacher_dashboard"),
                },
                {
                    "label": "Panel academico",
                    "href": reverse("tasks:professor_dashboard"),
                },
                {
                    "label": "Registrar estudiante",
                    "href": reverse("tasks:register_student"),
                },
                {
                    "label": "Centro de notificaciones",
                    "href": reverse("tasks:notifications_center"),
                },
                {
                    "label": "Gestion de usuarios",
                    "href": reverse("tasks:user_directory"),
                },
                {
                    "label": "Cerrar sesion",
                    "href": reverse("tasks:logout"),
                },
            ],
            "back_url": reverse("tasks:professor_dashboard"),
            "back_label": "Volver al panel academico",
            "can_manage_case": True,
        }

    return {
        "role_name": "Usuario",
        "menu_items": [
            {
                "label": "Cerrar sesion",
                "href": reverse("tasks:logout"),
            }
        ],
        "back_url": reverse("tasks:role_selection"),
        "back_label": "Volver al inicio",
        "can_manage_case": False,
    }


def _build_case_communication_page_context(request, case_code, **overrides):
    context = get_case_communication_context(case_code, request.user)
    context.update(_get_case_detail_shell_context(request))
    context.update(
        {
            "back_url": reverse("tasks:case_detail", kwargs={"case_code": case_code}),
            "back_label": "Volver al detalle academico",
            "validation_error": False,
            "draft_comment": "",
            "editing_comment_id": None,
            "editing_comment_error": "",
            "editing_comment_value": "",
            "current_user_id": request.user.id,
        }
    )
    context.update(overrides)
    return context


@login_required
def case_academic_communication(request, case_code):
    context = _build_case_communication_page_context(request, case_code)

    if request.method == "POST":
        if context["communication_forbidden"]:
            return render(
                request,
                "academic/case_academic_communication.html",
                context,
                status=403,
            )

        draft_comment = request.POST.get("comment", "")
        new_comment = AcademicComment(
            case=context["case"],
            author=request.user,
            message=draft_comment,
        )

        try:
            new_comment.full_clean()
        except ValidationError as error:
            context["validation_error"] = True
            context["draft_comment"] = draft_comment
            context["validation_message"] = error.message_dict["message"][0]
            return render(
                request,
                "academic/case_academic_communication.html",
                context,
                status=200,
            )

        new_comment.save()
        messages.success(request, "Comentario academico enviado correctamente.")
        return redirect("tasks:case_academic_communication", case_code=case_code)

    return render(
        request,
        "academic/case_academic_communication.html",
        context,
        status=403 if context["communication_forbidden"] else 200,
    )


def _render_case_forbidden(request):
    context = _get_case_detail_shell_context(request)
    context["case"] = None
    context["academic_comments_count"] = 0
    return render(
        request,
        "academic/student_case_history.html",
        {
            **context,
            "permission_error": (
                "No tienes permisos suficientes para acceder a este caso."
            ),
        },
        status=403,
    )


@login_required
def case_academic_communication_edit(request, case_code, comment_id):
    context = _build_case_communication_page_context(request, case_code)
    academic_comment = get_object_or_404(
        AcademicComment.objects.select_related("case"),
        pk=comment_id,
        case__code=case_code,
    )

    if request.method != "POST":
        return HttpResponseBadRequest("Only POST requests are allowed.")

    if context["communication_forbidden"] or not user_can_manage_academic_comment(
        request.user, academic_comment
    ):
        return render(
            request,
            "academic/case_academic_communication.html",
            context,
            status=403,
        )

    updated_message = request.POST.get("comment", "")
    academic_comment.message = updated_message

    try:
        academic_comment.full_clean()
    except ValidationError as error:
        context["editing_comment_id"] = academic_comment.id
        context["editing_comment_error"] = error.message_dict["message"][0]
        context["editing_comment_value"] = updated_message
        return render(
            request,
            "academic/case_academic_communication.html",
            context,
            status=200,
        )

    academic_comment.save()
    messages.success(request, "Comentario academico actualizado correctamente.")
    return redirect("tasks:case_academic_communication", case_code=case_code)


@login_required
def case_academic_communication_delete(request, case_code, comment_id):
    context = _build_case_communication_page_context(request, case_code)
    academic_comment = get_object_or_404(
        AcademicComment.objects.select_related("case"),
        pk=comment_id,
        case__code=case_code,
    )

    if request.method != "POST":
        return HttpResponseBadRequest("Only POST requests are allowed.")

    if context["communication_forbidden"] or not user_can_manage_academic_comment(
        request.user, academic_comment
    ):
        return render(
            request,
            "academic/case_academic_communication.html",
            context,
            status=403,
        )

    academic_comment.delete()
    messages.success(request, "Comentario academico eliminado correctamente.")
    return redirect("tasks:case_academic_communication", case_code=case_code)


@login_required
def case_history_create(request, case_code):
    if not _user_is_teacher(request.user):
        return _render_case_forbidden(request)

    academic_case = get_object_or_404(Case, code=case_code)

    if request.method != "POST":
        return HttpResponseBadRequest("Only POST requests are allowed.")

    history_entry = CaseHistoryEntry(
        case=academic_case,
        entry_type=request.POST.get("entry_type"),
        description=request.POST.get("description", "").strip(),
        author=request.user,
    )
    history_entry.full_clean()
    history_entry.save()

    return redirect("tasks:case_detail", case_code=case_code)


@login_required
def case_history_edit(request, case_code, entry_id):
    if not _user_is_teacher(request.user):
        return _render_case_forbidden(request)

    history_entry = get_object_or_404(
        CaseHistoryEntry.objects.select_related("case"),
        pk=entry_id,
        case__code=case_code,
    )

    if request.method != "POST":
        return HttpResponseBadRequest("Only POST requests are allowed.")

    history_entry.entry_type = request.POST.get("entry_type", history_entry.entry_type)
    history_entry.description = request.POST.get("description", history_entry.description)
    history_entry.author = request.user
    history_entry.full_clean()
    history_entry.save()

    return redirect("tasks:case_detail", case_code=case_code)


@login_required
def case_metric_update(request, case_code, metric_id):
    if not _user_is_teacher(request.user):
        return _render_case_forbidden(request)

    metric_score = get_object_or_404(
        CaseMetricScore.objects.select_related("case"),
        pk=metric_id,
        case__code=case_code,
    )

    if request.method != "POST":
        return HttpResponseBadRequest("Only POST requests are allowed.")

    metric_score.score = request.POST.get("score", metric_score.score)
    metric_score.updated_by = request.user
    metric_score.full_clean()
    metric_score.save()

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse(
            {
                "score": f"{metric_score.score:.1f}",
                "metric_id": metric_score.pk,
            }
        )

    return redirect("tasks:case_detail", case_code=case_code)


def _render_reassignment_forbidden(request, case_code):
    return render(
        request,
        "academic/case_reassignment.html",
        {
            "case_code": case_code,
            "permission_error": (
                "No tienes permisos suficientes para reasignar este caso. "
                "Solo los profesores pueden realizar esta accion."
            ),
        },
        status=403,
    )

@login_required(login_url="tasks:role_selection")
def case_reassignment(request, case_code):
    role_profile = getattr(request.user, "role_profile", None)

    if role_profile is None or role_profile.role != UserRole.TEACHER:
        return _render_reassignment_forbidden(request, case_code)

    case = get_object_or_404(Case, code=case_code, is_active=True)

    if request.method == "POST":
        new_student_id = request.POST.get("student_id", "").strip()
        reason = request.POST.get("reason", "").strip()

        try:
            reassign_case(
                case_code=case_code,
                new_student_id=int(new_student_id),
                reason=reason,
                author=request.user,
            )
            return redirect("tasks:case_detail", case_code=case_code)

        except (ValidationError, ValueError, Exception) as exc:
            error_message = (
                exc.message
                if hasattr(exc, "message")
                else str(exc)
            )
            context = get_case_reassignment_context(case_code)
            context["form_error"] = error_message
            return render(request, "academic/case_reassignment.html", context, status=422)

    context = get_case_reassignment_context(case_code)
    return render(request, "academic/case_reassignment.html", context)
@login_required(login_url="tasks:role_selection")
def student_case_panel(request):
    role_profile = getattr(request.user, "role_profile", None)
    student_profile = getattr(request.user, "student_profile", None)

    if (
        role_profile is None
        or role_profile.role != UserRole.STUDENT
        or student_profile is None
    ):
        return render(
            request,
            "academic/student_case_panel.html",
            {
                "dashboard_title": "Mis casos",
                "permission_error": (
                    "No tienes permisos suficientes para acceder a este panel."
                ),
                "role_name": "Estudiante",
            },
            status=403,
        )

    context = get_student_case_panel_context(student_profile)
    context["role_name"] = "Estudiante"
    return render(request, "academic/student_case_panel.html", context)

