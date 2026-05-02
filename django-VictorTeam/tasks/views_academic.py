"""Academic case views."""

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.core.exceptions import ValidationError

from tasks.models import Case, CaseHistoryEntry, CaseMetricScore, UserRole
from tasks.services.academic_history_service import get_case_detail_context
from tasks.services.student_metrics_service import get_student_metrics_context
from tasks.services.teacher_dashboard_service import get_professor_dashboard_context
from tasks.services.case_reassignment_service import (get_case_reassignment_context,
    reassign_case,
)
from tasks.services.student_case_panel_service import get_student_case_panel_context


ACADEMIC_COMMUNICATION_PREVIEW = [
    {
        "author": "Laura Medina",
        "role": "Profesor",
        "role_key": "teacher",
        "timestamp": "15/04/2026 08:10 a. m.",
        "body": (
            "Revisa la linea argumentativa del escrito. El sustento juridico va bien,"
            " pero hace falta precisar mejor el hecho generador del conflicto."
        ),
    },
    {
        "author": "Valentina Rojas",
        "role": "Estudiante",
        "role_key": "student",
        "timestamp": "15/04/2026 11:42 a. m.",
        "body": (
            "Ajuste la descripcion de los hechos y agregue la cronologia del caso."
            " Tambien incluire soporte documental en la siguiente revision."
        ),
    },
    {
        "author": "Laura Medina",
        "role": "Profesor",
        "role_key": "teacher",
        "timestamp": "16/04/2026 09:05 a. m.",
        "body": (
            "Perfecto. Para la siguiente entrega, incorpora una recomendacion"
            " concreta sobre la via procesal mas adecuada y deja trazabilidad del avance."
        ),
    },
]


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
def case_detail(request, case_code):
    role_profile = getattr(request.user, "role_profile", None)
    student_profile = getattr(request.user, "student_profile", None)

    if role_profile is not None and role_profile.role == UserRole.STUDENT:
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
    return render(request, "academic/student_case_history.html", context)


def _get_academic_shell_context(request, case_code):
    role_value = getattr(getattr(request.user, "role_profile", None), "role", None)

    if role_value == UserRole.STUDENT:
        return {
            "role_name": "Estudiante",
            "menu_items": [
                {
                    "label": "Menu principal",
                    "href": reverse("tasks:student_dashboard"),
                },
                {
                    "label": "Metricas academicas",
                    "href": reverse("tasks:student_academic_metrics"),
                },
                {
                    "label": "Detalle del caso",
                    "href": reverse("tasks:case_detail", kwargs={"case_code": case_code}),
                },
                {
                    "label": "Cerrar sesion",
                    "href": reverse("tasks:role_selection"),
                },
            ],
        }

    if role_value == UserRole.TEACHER:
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
                    "label": "Detalle del caso",
                    "href": reverse("tasks:case_detail", kwargs={"case_code": case_code}),
                },
                {
                    "label": "Cerrar sesion",
                    "href": reverse("tasks:role_selection"),
                },
            ],
        }

    return {
        "role_name": "Usuario",
        "menu_items": [
            {
                "label": "Cerrar sesion",
                "href": reverse("tasks:role_selection"),
            }
        ],
    }


@login_required
def case_academic_communication(request, case_code):
    context = get_case_detail_context(case_code)
    preview_state = request.GET.get("state", "").strip().lower()
    role_value = getattr(getattr(request.user, "role_profile", None), "role", None)
    has_permission = role_value in {UserRole.STUDENT, UserRole.TEACHER}
    is_forbidden_state = preview_state == "forbidden" or not has_permission

    communication_comments = list(ACADEMIC_COMMUNICATION_PREVIEW)
    if preview_state == "empty":
        communication_comments = []

    context.update(_get_academic_shell_context(request, case_code))
    context.update(
        {
            "page_title": "Comunicacion academica",
            "back_url": reverse("tasks:case_detail", kwargs={"case_code": case_code}),
            "back_label": "Volver al detalle academico",
            "communication_description": (
                "Observaciones, sugerencias y comentarios asociados al seguimiento"
                " academico del caso."
            ),
            "communication_comments": communication_comments,
            "has_communication_comments": bool(communication_comments),
            "communication_forbidden": is_forbidden_state,
            "validation_error": preview_state == "invalid" and not is_forbidden_state,
            "draft_comment": "   " if preview_state == "invalid" else "",
        }
    )

    return render(
        request,
        "academic/case_academic_communication.html",
        context,
        status=403 if is_forbidden_state else 200,
    )


def _render_case_forbidden(request):
    return render(
        request,
        "academic/student_case_history.html",
        {
            "permission_error": (
                "No tienes permisos suficientes para acceder a este caso."
            ),
        },
        status=403,
    )


@login_required
def case_history_create(request, case_code):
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

