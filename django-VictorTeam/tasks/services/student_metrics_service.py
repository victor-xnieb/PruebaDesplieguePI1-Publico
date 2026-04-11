"""Services for student academic metrics."""

from datetime import timedelta

from django.db.models import Avg
from django.utils.dateparse import parse_date

from tasks.models import Case, CaseMetricScore


def _clean_date(value):
    value = (value or "").strip()
    if not value:
        return None
    return parse_date(value)


def _format_average_attention(duration):
    if duration is None:
        return "Sin datos disponibles"

    total_minutes = max(0, int(duration.total_seconds() // 60))
    if total_minutes < 60:
        return "Menos de 1 hora"

    days = total_minutes // (24 * 60)
    hours = (total_minutes % (24 * 60)) // 60

    day_label = "dia" if days == 1 else "dias"
    hour_label = "hora" if hours == 1 else "horas"

    if days and hours:
        return f"{days} {day_label} {hours} {hour_label}"
    if days:
        return f"{days} {day_label}"
    return f"{hours} {hour_label}"


def _average_duration(durations):
    if not durations:
        return None
    return sum(durations, timedelta()) / len(durations)


def get_student_metrics_context(student, start_date="", end_date="", legal_area=""):
    base_cases = Case.objects.filter(student=student)
    legal_area_choices = list(
        base_cases.exclude(legal_area="")
        .order_by("legal_area")
        .values_list("legal_area", flat=True)
        .distinct()
    )

    cleaned_start_date = _clean_date(start_date)
    cleaned_end_date = _clean_date(end_date)
    cleaned_legal_area = (legal_area or "").strip()

    cases = base_cases.select_related("student", "professor").prefetch_related("metric_scores")

    if cleaned_start_date:
        cases = cases.filter(created_at__date__gte=cleaned_start_date)

    if cleaned_end_date:
        cases = cases.filter(created_at__date__lte=cleaned_end_date)

    if cleaned_legal_area:
        cases = cases.filter(legal_area=cleaned_legal_area)

    cases = cases.order_by("-created_at", "code")
    cases_list = list(cases)

    assigned_cases_count = len(cases_list)
    closed_cases = [
        academic_case
        for academic_case in cases_list
        if academic_case.status == Case.Status.CLOSED
    ]
    closed_cases_count = len(closed_cases)
    durations = [
        academic_case.updated_at - academic_case.created_at
        for academic_case in closed_cases
    ]
    average_attention = _average_duration(durations)
    average_attention_days = (
        round(average_attention.total_seconds() / 86400, 1)
        if average_attention is not None
        else None
    )

    average_score = CaseMetricScore.objects.filter(case__in=cases_list).aggregate(
        average_score=Avg("score")
    )["average_score"]
    average_score_display = (
        f"{average_score:.1f}" if average_score is not None else "Sin datos disponibles"
    )

    progress_percentage = (
        round((closed_cases_count / assigned_cases_count) * 100)
        if assigned_cases_count
        else 0
    )

    return {
        "student": student,
        "cases": cases_list,
        "assigned_cases_count": assigned_cases_count,
        "closed_cases_count": closed_cases_count,
        "progress_percentage": progress_percentage,
        "average_attention": average_attention,
        "average_attention_days": average_attention_days,
        "average_attention_display": _format_average_attention(average_attention),
        "average_score": average_score,
        "average_score_display": average_score_display,
        "has_records": assigned_cases_count > 0,
        "start_date": cleaned_start_date.isoformat() if cleaned_start_date else "",
        "end_date": cleaned_end_date.isoformat() if cleaned_end_date else "",
        "selected_legal_area": cleaned_legal_area,
        "legal_area_choices": legal_area_choices,
        "dashboard_title": "Metricas academicas",
    }
