from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_student, name='register_student'),
    path('', views.register_student, name='home'),  # Add this
    path('success/', views.success, name='success'),
]