from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.utils import timezone

from tasks.models import Case, CaseHistoryEntry, CaseMetricScore, Student, UserRole


DEMO_PASSWORD = "Demo12345*"


def _ensure_user(username, defaults, role=None, force_refresh=False):
    user_model = get_user_model()
    user, created = user_model.objects.get_or_create(username=username, defaults=defaults)

    changed_fields = []
    for field, value in defaults.items():
        current_value = getattr(user, field)
        if force_refresh or current_value in (None, ""):
            if current_value != value:
                setattr(user, field, value)
                changed_fields.append(field)

    if created or force_refresh:
        user.set_password(DEMO_PASSWORD)
        changed_fields.append("password")

    if changed_fields:
        user.save()

    if role:
        UserRole.objects.update_or_create(user=user, defaults={"role": role})

    return user


def _ensure_student(student_data, force_refresh=False):
    lookup = {"code": student_data["code"]}
    defaults = dict(student_data)

    if force_refresh:
        student, _ = Student.objects.update_or_create(code=student_data["code"], defaults=defaults)
        return student

    student, created = Student.objects.get_or_create(code=student_data["code"], defaults=defaults)
    if created:
        return student

    changed_fields = []
    for field, value in defaults.items():
        current_value = getattr(student, field)
        if current_value in (None, ""):
            setattr(student, field, value)
            changed_fields.append(field)

    if changed_fields:
        student.save(update_fields=changed_fields)

    return student


def _ensure_case(case_data, force_refresh=False):
    defaults = dict(case_data)
    code = defaults.pop("code")

    if force_refresh:
        academic_case, _ = Case.objects.update_or_create(code=code, defaults=defaults)
        return academic_case

    academic_case, created = Case.objects.get_or_create(code=code, defaults=defaults)
    if created:
        return academic_case

    changed_fields = []
    for field, value in defaults.items():
        current_value = getattr(academic_case, field)
        if current_value in (None, ""):
            setattr(academic_case, field, value)
            changed_fields.append(field)

    if changed_fields:
        academic_case.save(update_fields=changed_fields)

    return academic_case


def _ensure_metric(academic_case, category, score, updated_by, force_refresh=False):
    if force_refresh:
        CaseMetricScore.objects.update_or_create(
            case=academic_case,
            category=category,
            defaults={"score": score, "updated_by": updated_by},
        )
        return

    CaseMetricScore.objects.get_or_create(
        case=academic_case,
        category=category,
        defaults={"score": score, "updated_by": updated_by},
    )


def _ensure_history_entry(academic_case, entry_type, description, author):
    CaseHistoryEntry.objects.get_or_create(
        case=academic_case,
        entry_type=entry_type,
        description=description,
        defaults={"author": author},
    )


def ensure_academic_demo_data(force_refresh=False):
    professor = _ensure_user(
        "profesor.demo",
        {
            "first_name": "Diego",
            "last_name": "Cortes",
            "email": "profesor.demo@icesi.edu.co",
            "is_staff": True,
        },
        role=UserRole.TEACHER,
        force_refresh=force_refresh,
    )
    second_professor = _ensure_user(
        "profesora.demo",
        {
            "first_name": "Paula",
            "last_name": "Benitez",
            "email": "profesora.demo@icesi.edu.co",
            "is_staff": True,
        },
        role=UserRole.TEACHER,
        force_refresh=force_refresh,
    )
    student_user = _ensure_user(
        "estudiante_demo",
        {
            "first_name": "Maria",
            "last_name": "Perez",
            "email": "estudiante.demo@icesi.edu.co",
        },
        role=UserRole.STUDENT,
        force_refresh=force_refresh,
    )
    second_student_user = _ensure_user(
        "estudiante_segundo",
        {
            "first_name": "Santiago",
            "last_name": "Rojas",
            "email": "santiago.rojas@icesi.edu.co",
        },
        role=UserRole.STUDENT,
        force_refresh=force_refresh,
    )
    third_student_user = _ensure_user(
        "estudiante_tercero",
        {
            "first_name": "Luisa",
            "last_name": "Torres",
            "email": "luisa.torres@icesi.edu.co",
        },
        role=UserRole.STUDENT,
        force_refresh=force_refresh,
    )

    students_data = [
        {
            "name": "Maria Perez",
            "code": "2026003",
            "program": "Derecho",
            "academic_load": 18,
            "first_name": "Maria",
            "last_name": "Perez",
            "email": "estudiante.demo@icesi.edu.co",
            "phone_number": "3001234567",
            "address": "Calle 21 # 14-33",
            "city": "Cali",
            "eps": "Sura",
            "emergency_contact": "Ana Perez - 3151237788",
        },
        {
            "name": "Santiago Rojas",
            "code": "2026004",
            "program": "Derecho",
            "academic_load": 17,
            "first_name": "Santiago",
            "last_name": "Rojas",
            "email": "santiago.rojas@icesi.edu.co",
            "phone_number": "3017778899",
            "address": "Carrera 8 # 44-20",
            "city": "Cali",
            "eps": "Coomeva",
            "emergency_contact": "Rosa Rojas - 3208879911",
        },
        {
            "name": "Luisa Torres",
            "code": "2026005",
            "program": "Derecho",
            "academic_load": 16,
            "first_name": "Luisa",
            "last_name": "Torres",
            "email": "luisa.torres@icesi.edu.co",
            "phone_number": "3174560987",
            "address": "Avenida 5N # 18-11",
            "city": "Cali",
            "eps": "Sanitas",
            "emergency_contact": "Carlos Torres - 3111002244",
        },
    ]

    students = {}
    for student_data in students_data:
        student = _ensure_student(student_data, force_refresh=force_refresh)
        students[student.code] = student

    if force_refresh or students["2026003"].user_id is None:
        students["2026003"].user = student_user
        students["2026003"].save(update_fields=["user"])
    if force_refresh or students["2026004"].user_id is None:
        students["2026004"].user = second_student_user
        students["2026004"].save(update_fields=["user"])
    if force_refresh or students["2026005"].user_id is None:
        students["2026005"].user = third_student_user
        students["2026005"].save(update_fields=["user"])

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
        academic_case = _ensure_case(case_data, force_refresh=force_refresh)
        created_cases.append(academic_case)

        for category, score in metrics.items():
            _ensure_metric(
                academic_case,
                category,
                score,
                updated_by=academic_case.professor,
                force_refresh=force_refresh,
            )

        for entry_type, description in history_entries:
            _ensure_history_entry(
                academic_case,
                entry_type,
                description,
                author=academic_case.professor,
            )

    return {
        "professor": professor,
        "second_professor": second_professor,
        "student_user": student_user,
        "student_users": [student_user, second_student_user, third_student_user],
        "cases": created_cases,
    }
