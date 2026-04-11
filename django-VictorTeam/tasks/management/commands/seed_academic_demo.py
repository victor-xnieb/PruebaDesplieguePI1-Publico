from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from tasks.models import Case, CaseHistoryEntry, CaseMetricScore, Student, UserRole


class Command(BaseCommand):
    help = "Create or refresh demo data for the academic case history module."

    def handle(self, *args, **options):
        user_model = get_user_model()

        professor, created = user_model.objects.get_or_create(
            username="profesor.demo",
            defaults={
                "first_name": "Diego",
                "last_name": "Cortes",
                "email": "profesor.demo@icesi.edu.co",
                "is_staff": True,
            },
        )
        if created:
            professor.set_password("Demo12345*")
        professor.is_staff = True
        professor.save()

        second_professor, created = user_model.objects.get_or_create(
            username="profesora.demo",
            defaults={
                "first_name": "Paula",
                "last_name": "Benitez",
                "email": "profesora.demo@icesi.edu.co",
                "is_staff": True,
            },
        )
        if created:
            second_professor.set_password("Demo12345*")
        second_professor.is_staff = True
        second_professor.save()

        students_data = [
            {
                "name": "Maria Perez",
                "code": "2026003",
                "program": "Derecho",
                "academic_load": 18,
            },
            {
                "name": "Santiago Rojas",
                "code": "2026004",
                "program": "Derecho",
                "academic_load": 17,
            },
            {
                "name": "Luisa Torres",
                "code": "2026005",
                "program": "Derecho",
                "academic_load": 16,
            },
        ]

        students = {}
        for student_data in students_data:
            student, _ = Student.objects.update_or_create(
                code=student_data["code"],
                defaults=student_data,
            )
            students[student.code] = student

        student_user, created = user_model.objects.get_or_create(
            username="estudiante_demo",
            defaults={
                "first_name": "Estudiante",
                "last_name": "Demo",
                "email": "estudiante.demo@icesi.edu.co",
            },
        )
        if created:
            student_user.set_password("Demo12345*")
            student_user.save()

        UserRole.objects.update_or_create(
            user=student_user,
            defaults={"role": UserRole.STUDENT},
        )
        students["2026003"].user = student_user
        students["2026003"].save(update_fields=["user"])

        today = timezone.localdate()
        cases_data = [
            {
                "code": "CJ-2026-184",
                "title": "Division de bienes de sociedad conyugal",
                "description": (
                    "El caso trata de la division de bienes de la sociedad conyugal. "
                    "Se requiere realizar inventario de bienes comunes, valoracion y "
                    "negociacion para reparto equitativo."
                ),
                "legal_area": "Civil",
                "status": Case.Status.IN_PROGRESS,
                "priority": Case.Priority.HIGH,
                "due_date": today + timedelta(days=15),
                "student": students["2026003"],
                "professor": professor,
                "metrics": {
                    CaseMetricScore.Category.PUBLIC_ATTENTION: Decimal("4.6"),
                    CaseMetricScore.Category.CONCEPTUALIZATION: Decimal("4.3"),
                    CaseMetricScore.Category.TIME_MANAGEMENT: Decimal("5.0"),
                    CaseMetricScore.Category.CONCILIATION: Decimal("3.9"),
                },
                "history_entries": [
                    (
                        CaseHistoryEntry.EntryType.ASSIGNMENT,
                        "La tarea fue asignada y sera supervisada por el Prof. Diego Cortes.",
                    ),
                    (
                        CaseHistoryEntry.EntryType.PROGRESS,
                        "Se reunieron las evidencias iniciales del caso y se organizaron los soportes.",
                    ),
                    (
                        CaseHistoryEntry.EntryType.FEEDBACK,
                        "Se recomienda profundizar en la identificacion de bienes adquiridos antes del matrimonio.",
                    ),
                ],
            },
            {
                "code": "LAB-115",
                "title": "Despido sin justa causa",
                "description": (
                    "Seguimiento academico de un proceso laboral por posible despido "
                    "sin justa causa con necesidad de revision de soportes y linea argumental."
                ),
                "legal_area": "Laboral",
                "status": Case.Status.IN_PROGRESS,
                "priority": Case.Priority.MEDIUM,
                "due_date": today + timedelta(days=9),
                "student": students["2026004"],
                "professor": second_professor,
                "metrics": {
                    CaseMetricScore.Category.PUBLIC_ATTENTION: Decimal("4.1"),
                    CaseMetricScore.Category.CONCEPTUALIZATION: Decimal("3.8"),
                    CaseMetricScore.Category.TIME_MANAGEMENT: Decimal("4.4"),
                    CaseMetricScore.Category.PROCEDURAL_ACTIONS: Decimal("3.7"),
                },
                "history_entries": [
                    (
                        CaseHistoryEntry.EntryType.ASSIGNMENT,
                        "Caso laboral asignado para seguimiento de estrategia juridica.",
                    ),
                    (
                        CaseHistoryEntry.EntryType.REVIEW,
                        "Se reviso la coherencia entre hechos, pretensiones y evidencia documental.",
                    ),
                ],
            },
            {
                "code": "FAM-308",
                "title": "Custodia y alimentos",
                "description": (
                    "Seguimiento academico del caso de familia enfocado en la "
                    "organizacion de la teoria del caso y la preparacion de audiencia."
                ),
                "legal_area": "Familiar",
                "status": Case.Status.PENDING,
                "priority": Case.Priority.LOW,
                "due_date": today + timedelta(days=20),
                "student": students["2026005"],
                "professor": professor,
                "metrics": {
                    CaseMetricScore.Category.PUBLIC_ATTENTION: Decimal("3.8"),
                    CaseMetricScore.Category.CONCEPTUALIZATION: Decimal("4.1"),
                    CaseMetricScore.Category.TIME_MANAGEMENT: Decimal("3.6"),
                },
                "history_entries": [
                    (
                        CaseHistoryEntry.EntryType.ASSIGNMENT,
                        "Caso familiar asignado para seguimiento de cargas procesales y plan de trabajo.",
                    ),
                    (
                        CaseHistoryEntry.EntryType.PROGRESS,
                        "Se identificaron los documentos pendientes para la audiencia preliminar.",
                    ),
                ],
            },
        ]

        created_cases = []
        for case_data in cases_data:
            metrics = case_data.pop("metrics")
            history_entries = case_data.pop("history_entries")
            academic_case, _ = Case.objects.update_or_create(
                code=case_data["code"],
                defaults=case_data,
            )
            created_cases.append(academic_case)

            for category, score in metrics.items():
                CaseMetricScore.objects.update_or_create(
                    case=academic_case,
                    category=category,
                    defaults={
                        "score": score,
                        "updated_by": academic_case.professor,
                    },
                )
            academic_case.metric_scores.exclude(category__in=metrics.keys()).delete()

            existing_descriptions = set(
                academic_case.history_entries.values_list("description", flat=True)
            )
            for index, (entry_type, description) in enumerate(history_entries, start=1):
                if description in existing_descriptions:
                    continue
                history_entry = CaseHistoryEntry.objects.create(
                    case=academic_case,
                    entry_type=entry_type,
                    description=description,
                    author=academic_case.professor,
                )
                CaseHistoryEntry.objects.filter(pk=history_entry.pk).update(
                    created_at=timezone.now() - timedelta(days=(len(history_entries) - index + 1) * 3)
                )

        self.stdout.write(self.style.SUCCESS("Demo academic data created successfully."))
        self.stdout.write("Login professor demo: profesor.demo / Demo12345*")
        self.stdout.write("Login professor demo 2: profesora.demo / Demo12345*")
        self.stdout.write("Login student demo: estudiante_demo / Demo12345*")
        for academic_case in created_cases:
            self.stdout.write(f"Case detail URL: /cases/{academic_case.code}/")
        self.stdout.write("Professor dashboard URL: /professor/dashboard/")
        self.stdout.write("Student metrics URL: /students/metrics/")
