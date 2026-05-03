from django.urls import path
from . import views
from . import views_academic

app_name = "tasks"

urlpatterns = [
    path("", views.role_selection, name="role_selection"),
    path("login/", views.role_login, name="role_login"),
    path("logout/", views.logout_view, name="logout"),
    path("access/success/", views.access_success, name="access_success"),
    path("dashboard/student/", views.student_dashboard, name="student_dashboard"),
    path("dashboard/teacher/", views.teacher_dashboard, name="teacher_dashboard"),
    path("notifications/", views.notifications_center, name="notifications_center"),
    path("notifications/<str:notification_id>/", views.notification_detail, name="notification_detail"),
    path("users/", views.user_directory, name="user_directory"),
    path(
        "users/internal/register/",
        views.internal_user_register,
        name="internal_user_register",
    ),
    path(
        "users/<int:user_id>/personal-data/",
        views.personal_data_update_view,
        name="personal_data_update",
    ),
    path("students/register/", views.register_student, name="register_student"),
    path("students/register/success/", views.success, name="success"),
    path(
        "professor/dashboard/",
        views_academic.professor_dashboard,
        name="professor_dashboard",
    ),
    path(
        "students/metrics/",
        views_academic.student_academic_metrics,
        name="student_academic_metrics",
    ),
    path(
        "cases/<str:case_code>/reassign/",
        views_academic.case_reassignment,
        name="case_reassignment",
    ),
    path(
        "students/<int:student_id>/metrics/",
        views_academic.student_academic_metrics,
        name="student_academic_metrics_detail",
    ),
    path(
        "academic/notifications/",
        views_academic.case_assignment_notifications,
        name="case_assignment_notifications",
    ),
    path(
        "academic/alerts/",
        views_academic.academic_alerts,
        name="academic_alerts",
    ),
     path(
        "dashboard/student/cases/",
        views_academic.student_case_panel,
        name="student_case_panel",
    ),
    path("cases/<str:case_code>/", views_academic.case_detail, name="case_detail"),
    path(
        "cases/<str:case_code>/communication/",
        views_academic.case_academic_communication,
        name="case_academic_communication",
    ),
    path(
        "cases/<str:case_code>/communication/<int:comment_id>/edit/",
        views_academic.case_academic_communication_edit,
        name="case_academic_communication_edit",
    ),
    path(
        "cases/<str:case_code>/communication/<int:comment_id>/delete/",
        views_academic.case_academic_communication_delete,
        name="case_academic_communication_delete",
    ),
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
