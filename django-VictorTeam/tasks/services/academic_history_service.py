"""Academic history services."""

from django.shortcuts import get_object_or_404

from tasks.models import Case, CaseMetricScore


def get_case_detail_context(case_code):
    academic_case = get_object_or_404(
        Case.objects.select_related("student", "professor").prefetch_related(
            "history_entries",
            "metric_scores",
        ),
        code=case_code,
    )

    metrics_by_category = {
        metric.category: metric for metric in academic_case.metric_scores.all()
    }
    metric_rows = [
        {
            "value": category.value,
            "label": category.label,
            "metric": metrics_by_category.get(category.value),
        }
        for category in CaseMetricScore.Category
    ]

    return {
        "case": academic_case,
        "history_entries": academic_case.history_entries.all(),
        "metrics_by_category": metrics_by_category,
        "metric_categories": CaseMetricScore.Category,
        "metric_rows": metric_rows,
        "academic_comments_count": academic_case.academic_comments.count(),
    }
