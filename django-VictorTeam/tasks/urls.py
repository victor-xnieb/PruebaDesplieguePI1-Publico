from django.urls import path
from . import views

urlpatterns = [
    path('', views.role_selection, name='role_selection'),
    path('login/', views.role_login, name='role_login'),
    path('access/success/', views.access_success, name='access_success'),
    path('dashboard/student/', views.student_dashboard, name='student_dashboard'),
    path('dashboard/teacher/', views.teacher_dashboard, name='teacher_dashboard'),
]
