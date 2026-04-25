from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .models import Student, UserRole
from .services.case_assignment_notification_service import (
    get_dashboard_case_notification_cards,
)


def register_student(request):
    error = None
    form_data = {
        "first_name": "",
        "last_name": "",
        "email": "",
        "phone_number": "",
        "eps": "",
    }

    if request.method == "POST":
        form_data = {key: request.POST.get(key, "").strip() for key in form_data}
        document_file = request.FILES.get("document_file")
        required_values = (
            form_data["first_name"],
            form_data["last_name"],
            form_data["eps"],
            document_file,
        )

        if all(required_values):
            if not document_file.name.lower().endswith(".pdf"):
                error = "El documento debe cargarse en formato PDF."
            elif document_file.content_type not in {"application/pdf", "application/x-pdf"}:
                error = "El archivo cargado no corresponde a un PDF valido."
            else:
                try:
                    with transaction.atomic():
                        student = Student.objects.create(
                            name=f"{form_data['first_name']} {form_data['last_name']}".strip(),
                            code=document_file.name,
                            program="Pendiente de asignacion",
                            academic_load=0,
                            first_name=form_data["first_name"],
                            last_name=form_data["last_name"],
                            email=form_data["email"],
                            phone_number=form_data["phone_number"],
                            document_name=document_file.name,
                            document_file=document_file,
                            eps=form_data["eps"],
                        )
                    request.session["registered_student_id"] = student.id
                    return redirect("tasks:success")
                except IntegrityError:
                    error = "Ya existe un estudiante registrado con ese documento."
        else:
            error = "Completa todos los campos obligatorios para continuar."

    return render(request, "student_registration_form.html", {"error": error, "form_data": form_data})



def role_selection(request):
    if request.method == 'POST':
        selected_role = request.POST.get('role')
        allowed_roles = {choice[0] for choice in UserRole.ROLE_CHOICES}

        if selected_role in allowed_roles:
            request.session['selected_role'] = selected_role
            return redirect('tasks:role_login')

    return render(request, 'role_selection.html', {
        'roles': UserRole.ROLE_CHOICES,
    })


def role_login(request):
    selected_role = request.session.get('selected_role')
    allowed_roles = dict(UserRole.ROLE_CHOICES)

    if selected_role not in allowed_roles:
        return redirect('tasks:role_selection')

    error = None

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not UserRole.objects.filter(user__username=username).exists():
            error = 'El usuario no existe.'
        else:
            user = authenticate(request, username=username, password=password)

            if user is None:
                error = 'La contrasena es incorrecta.'
            else:
                user_role = getattr(user, 'role_profile', None)

                if user_role is None or user_role.role != selected_role:
                    error = 'Este usuario no tiene permisos para ingresar con el rol seleccionado.'
                else:
                    login(request, user)
                    return redirect('tasks:access_success')

    return render(request, 'role_login.html', {
        'selected_role': selected_role,
        'selected_role_label': allowed_roles[selected_role],
        'error': error,
    })


@login_required(login_url='tasks:role_selection')
def access_success(request):
    role_profile = getattr(request.user, 'role_profile', None)

    if role_profile is None:
        return render(request, 'access_success.html', {
            'user_role': '',
        })

    dashboard_by_role = {
        UserRole.STUDENT: 'tasks:student_dashboard',
        UserRole.TEACHER: 'tasks:teacher_dashboard',
        UserRole.ADMIN: 'tasks:access_success',
    }

    destination = dashboard_by_role.get(role_profile.role, 'tasks:access_success')

    if destination != 'tasks:access_success':
        return redirect(destination)

    return render(request, 'access_success.html', {
        'user_role': role_profile.get_role_display(),
    })


def success(request):
    student_id = request.session.pop("registered_student_id", None)
    student = None
    if student_id:
        student = get_object_or_404(Student, id=student_id)
    return render(request, "student_registration_success.html", {"student": student})


@login_required(login_url='tasks:role_selection')
def logout_view(request):
    logout(request)
    request.session.pop('selected_role', None)
    return redirect('tasks:role_selection')


@login_required(login_url='tasks:role_selection')
def student_dashboard(request):
    notifications = get_dashboard_case_notification_cards(request.user)

    services = [
        {'name': 'Revisar mis casos', 'color': '#4ec67d', 'url': '#'},
        {
            'name': 'Obtener metricas academicas',
            'color': '#000000',
            'url': reverse('tasks:student_academic_metrics'),
        },
        {'name': 'Revisar notas asociadas a casos', 'color': '#d56a14', 'url': '#'},
        {'name': 'Revisar mis asistencias', 'color': '#9747ff', 'url': '#'},
    ]

    return render(request, 'student_dashboard.html', {
        'notifications': notifications,
        'services': services,
        'role_name': 'Estudiante',
    })


@login_required(login_url='tasks:role_selection')
def teacher_dashboard(request):
    notifications = get_dashboard_case_notification_cards(request.user)

    services = [
        {'name': 'Registrar estudiante', 'color': '#4ec67d', 'url': 'register_student'},
        {'name': 'Panel academico', 'color': '#000000', 'url': 'professor_dashboard'},
        {'name': 'Registrar notas', 'color': '#d56a14', 'url': '#'},
        {'name': 'Crear observaciones', 'color': '#9747ff', 'url': '#'},
    ]

    return render(request, 'teacher_dashboard.html', {
        'notifications': notifications,
        'services': services,
        'role_name': 'Profesor',
    })
