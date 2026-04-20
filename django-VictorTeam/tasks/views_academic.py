"""Academic case views."""

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from tasks.models import Case, CaseHistoryEntry, CaseMetricScore, UserRole
from tasks.services.academic_history_service import get_case_detail_context
from tasks.services.academic_alert_service import (
    get_active_alerts_for_user,
    validate_deadline_alerts,
)
from tasks.services.student_metrics_service import get_student_metrics_context
from tasks.services.teacher_dashboard_service import get_professor_dashboard_context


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


@login_required
def case_detail(request, case_code):
    context = get_case_detail_context(case_code)
    return render(request, "academic/student_case_history.html", context)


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
