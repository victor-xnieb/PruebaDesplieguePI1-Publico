from django.contrib.auth.models import User
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Student(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="student_profile",
    )
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    program = models.CharField(max_length=100)
    academic_load = models.PositiveIntegerField()
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    document_name = models.CharField(max_length=255, blank=True)
    document_file = models.FileField(upload_to="student_documents/", blank=True)
    eps = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if self.first_name or self.last_name:
            self.name = " ".join(part for part in [self.first_name, self.last_name] if part).strip()
        if self.document_name and not self.code:
            self.code = self.document_name
        super().save(*args, **kwargs)

class UserRole(models.Model):
    STUDENT = "student"
    TEACHER = "teacher"
    ADMIN = "admin"

    ROLE_CHOICES = [
        (STUDENT, "Estudiante"),
        (TEACHER, "Profesor"),
        (ADMIN, "Administrador"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="role_profile")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"


class Case(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pendiente"
        IN_PROGRESS = "in_progress", "En proceso"
        CLOSED = "closed", "Cerrado"

    class Priority(models.TextChoices):
        LOW = "low", "Prioridad baja"
        MEDIUM = "medium", "Prioridad media"
        HIGH = "high", "Prioridad alta"

    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=255)
    description = models.TextField()
    legal_area = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=Status.choices)
    priority = models.CharField(max_length=20, choices=Priority.choices)
    due_date = models.DateField()
    is_active = models.BooleanField(default=True)
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="cases",
    )
    professor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="cases_in_charge",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["due_date", "code"]

    def __str__(self):
        return self.code

    def save(self, *args, **kwargs):
        previous_state = None
        is_new = self.pk is None

        if not is_new:
            previous_state = (
                Case.objects.filter(pk=self.pk)
                .values("student_id", "professor_id")
                .first()
            )

        super().save(*args, **kwargs)

        from tasks.services.case_assignment_notification_service import (
            generate_case_assignment_notifications,
        )

        generate_case_assignment_notifications(
            self,
            created=is_new,
            previous_state=previous_state,
        )


class CaseHistoryEntry(models.Model):
    class EntryType(models.TextChoices):
        ASSIGNMENT = "assignment", "Asignacion"
        PROGRESS = "progress", "Avance"
        FEEDBACK = "feedback", "Retroalimentacion"
        REVIEW = "review", "Revision"

    case = models.ForeignKey(
        Case,
        on_delete=models.CASCADE,
        related_name="history_entries",
    )
    entry_type = models.CharField(max_length=20, choices=EntryType.choices)
    description = models.TextField()
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="case_history_entries",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.case.code} - {self.get_entry_type_display()}"


class CaseMetricScore(models.Model):
    class Category(models.TextChoices):
        PUBLIC_ATTENTION = "public_attention", "Atencion al publico"
        CONCEPTUALIZATION = "conceptualization", "Conceptualizacion"
        TIME_MANAGEMENT = "time_management", "Manejo de tiempos"
        PROCEDURAL_ACTIONS = "procedural_actions", "Actuaciones procesales"
        CONCILIATION = "conciliation", "Conciliacion"

    case = models.ForeignKey(
        Case,
        on_delete=models.CASCADE,
        related_name="metric_scores",
    )
    category = models.CharField(max_length=50, choices=Category.choices)
    score = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="case_metric_scores",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["case", "category"],
                name="unique_case_metric_category",
            )
        ]
        ordering = ["category"]

    def __str__(self):
        return f"{self.case.code} - {self.get_category_display()}"


class CaseAssignmentNotification(models.Model):
    class NotificationType(models.TextChoices):
        ASSIGNED = "assigned", "Caso asignado"
        REASSIGNED = "reassigned", "Caso reasignado"

    case = models.ForeignKey(
        Case,
        on_delete=models.CASCADE,
        related_name="assignment_notifications",
    )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="case_assignment_notifications",
    )
    notification_type = models.CharField(
        max_length=20,
        choices=NotificationType.choices,
    )
    title = models.CharField(max_length=160)
    message = models.TextField()
    is_new = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.get_notification_type_display()} - {self.case.code}"
