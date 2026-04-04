from django import template

register = template.Library()


@register.filter
def get_item(mapping, key):
    if mapping is None:
        return None
    return mapping.get(key)


@register.filter
def priority_class(priority):
    return {
        "high": "chip--priority-high",
        "medium": "chip--priority-medium",
        "low": "chip--priority-low",
    }.get(priority, "chip--priority-low")


@register.filter
def status_class(status):
    return {
        "pending": "chip--status-pending",
        "in_progress": "chip--status-in-progress",
        "closed": "chip--status-closed",
    }.get(status, "chip--status-pending")


@register.filter
def score_bucket(score):
    if score in (None, ""):
        return "empty"

    numeric_score = float(score)
    if numeric_score >= 4.0:
        return "good"
    if numeric_score >= 3.0:
        return "warning"
    return "danger"


@register.filter
def score_variant(score):
    bucket = score_bucket(score)
    return {
        "good": "metric-row__value--good",
        "warning": "metric-row__value--warning",
        "danger": "metric-row__value--danger",
        "empty": "metric-row__value--empty",
    }[bucket]
