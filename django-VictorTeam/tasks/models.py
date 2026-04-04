from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Student(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    program = models.CharField(max_length=100)
    academic_load = models.PositiveIntegerField()

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.code} - {self.name}"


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
