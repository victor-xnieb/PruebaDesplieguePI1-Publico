from django.contrib import admin

from .models import Case, CaseAssignmentNotification, CaseHistoryEntry, CaseMetricScore, Student
from .models import AcademicAlert, Case, CaseHistoryEntry, CaseMetricScore, Student
from .models import UserRole


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "user", "email", "eps", "academic_load", "document_name")
    search_fields = (
        "code",
        "name",
        "first_name",
        "last_name",
        "email",
        "document_name",
        "eps",
        "user__username",
    )


admin.site.register(UserRole)


class CaseHistoryEntryInline(admin.TabularInline):
    model = CaseHistoryEntry
    extra = 0


class CaseMetricScoreInline(admin.TabularInline):
    model = CaseMetricScore
    extra = 0


@admin.register(Case)
class CaseAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "student", "professor", "priority", "status", "due_date")
    list_filter = ("priority", "status", "legal_area", "is_active")
    search_fields = ("code", "title", "student__name", "student__code")
    inlines = (CaseHistoryEntryInline, CaseMetricScoreInline)


@admin.register(CaseHistoryEntry)
class CaseHistoryEntryAdmin(admin.ModelAdmin):
    list_display = ("case", "entry_type", "author", "created_at")
    list_filter = ("entry_type", "created_at")
    search_fields = ("case__code", "description", "author__username")


@admin.register(CaseMetricScore)
class CaseMetricScoreAdmin(admin.ModelAdmin):
    list_display = ("case", "category", "score", "updated_by", "updated_at")
    list_filter = ("category", "updated_at")
    search_fields = ("case__code",)


@admin.register(CaseAssignmentNotification)
class CaseAssignmentNotificationAdmin(admin.ModelAdmin):
    list_display = ("case", "recipient", "notification_type", "is_new", "created_at")
    list_filter = ("notification_type", "is_new", "created_at")
    search_fields = ("case__code", "title", "message", "recipient__username")


@admin.register(AcademicAlert)
class AcademicAlertAdmin(admin.ModelAdmin):
    list_display = (
        "case",
        "recipient",
        "alert_type",
        "attention_level",
        "due_date_snapshot",
        "is_active",
        "created_at",
    )
    list_filter = ("alert_type", "attention_level", "is_active", "due_date_snapshot")
    search_fields = ("case__code", "case__title", "recipient__username", "message")
