from django.urls import path

from tasks import views_academic

app_name = "tasks"

urlpatterns = [
    path(
        "professor/dashboard/",
        views_academic.professor_dashboard,
        name="professor_dashboard",
    ),
    path("cases/<str:case_code>/", views_academic.case_detail, name="case_detail"),
    path(
        "cases/<str:case_code>/history/create/",
        views_academic.case_history_create,
        name="case_history_create",
    ),
    path(
        "cases/<str:case_code>/history/<int:entry_id>/edit/",
        views_academic.case_history_edit,
        name="case_history_edit",
    ),
    path(
        "cases/<str:case_code>/metrics/<int:metric_id>/update/",
        views_academic.case_metric_update,
        name="case_metric_update",
    ),
]
