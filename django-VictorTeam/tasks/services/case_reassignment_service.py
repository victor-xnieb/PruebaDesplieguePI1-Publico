from django.core.exceptions import ValidationError
from django.db import transaction

from tasks.models import Case, CaseHistoryEntry, Student


MAX_ACTIVE_CASES = 5


def get_case_reassignment_context(case_code):
    case = Case.objects.select_related("student", "professor").get(
        code=case_code, is_active=True
    )

    all_students = Student.objects.exclude(pk=case.student.pk).order_by("name")

    students_with_load = []
    for student in all_students:
        active_cases = student.cases.filter(is_active=True).count()
        students_with_load.append(
            {
                "student": student,
                "active_cases": active_cases,
                "is_available": active_cases < MAX_ACTIVE_CASES,
            }
        )

    reassignment_entries = case.history_entries.filter(
        entry_type=CaseHistoryEntry.EntryType.ASSIGNMENT
    ).select_related("author")

    return {
        "case": case,
        "students_with_load": students_with_load,
        "reassignment_entries": reassignment_entries,
    }


def reassign_case(case_code, new_student_id, reason, author):
    reason = reason.strip() if reason else ""
    if not reason:
        raise ValidationError("El motivo de la reasignacion es obligatorio.")

    case = Case.objects.select_related("student").get(code=case_code, is_active=True)
    new_student = Student.objects.get(pk=new_student_id)

    if new_student.pk == case.student.pk:
        raise ValidationError(
            "El estudiante seleccionado ya tiene asignado este caso."
        )

    active_cases = new_student.cases.filter(is_active=True).count()
    if active_cases >= MAX_ACTIVE_CASES:
        raise ValidationError(
            f"{new_student.name} no esta disponible: tiene {active_cases} casos activos "
            f"(maximo permitido: {MAX_ACTIVE_CASES})."
        )

    previous_student_name = case.student.name

    with transaction.atomic():
        case.student = new_student
        case.save(update_fields=["student", "updated_at"])

        CaseHistoryEntry.objects.create(
            case=case,
            entry_type=CaseHistoryEntry.EntryType.ASSIGNMENT,
            description=(
                f"Caso reasignado de {previous_student_name} a {new_student.name}. "
                f"Motivo: {reason}"
            ),
            author=author,
        )

    return case