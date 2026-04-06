from django.contrib import admin
from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "email", "eps", "academic_load", "document_name")
    search_fields = ("code", "name", "first_name", "last_name", "email", "document_name", "eps")
