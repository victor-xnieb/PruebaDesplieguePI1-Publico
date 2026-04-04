"""Academic case views."""

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from tasks.models import Case, CaseHistoryEntry, CaseMetricScore
from tasks.services.academic_history_service import get_case_detail_context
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
