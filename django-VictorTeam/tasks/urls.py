from django.urls import path
from . import views

urlpatterns = [
    path('', views.role_selection, name='role_selection'),
    path('login/', views.role_login, name='role_login'),
    path('logout/', views.logout_view, name='logout'),
    path('access/success/', views.access_success, name='access_success'),
    path('dashboard/student/', views.student_dashboard, name='student_dashboard'),
    path('dashboard/teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('students/register/', views.register_student, name='register_student'),
    path('students/register/success/', views.success, name='success'),
]
