from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .models import Student, UserRole


def get_student_notifications():
    return [
        {
            'title': 'CJ-2026-184',
            'description': 'El caso CJ-2026-184 requiere una actuacion obligatoria antes del 18 de marzo de 2026',
            'color': '#ff1515',
        },
        {
            'title': 'Actualizacion requerida en seguimiento academico',
            'description': 'Tienes una observacion sin atender en tu panel de seguimiento. Es necesario revisarla y dar respuesta cuanto antes para mantener al dia tu proceso y evitar consecuencias academicas.',
            'color': '#eff043',
        },
        {
            'title': 'Nuevo caso asignado',
            'description': 'Andres, un nuevo caso con codigo FAM-308 se te ha asignado. Revisa tu panel de casos para ver mas informacion sobre el.',
            'color': '#5b57ec',
        },
    ]


def get_teacher_notifications():
    return [
        {
            'title': 'Caso proximo a vencer',
            'description': 'El caso CJ-2026-184 asignado a Andres Zeng tiene una fecha limite dentro de las proximas 24 horas. Revisa el avance del caso y valida si se requiere intervencion o reasignacion.',
            'color': '#ff1515',
        },
        {
            'title': 'Acumulacion de memos',
            'description': 'El estudiante Juan Torres alcanzo 3 memos disciplinarios. El sistema genero una alerta de sancion automatica y requiere revision del profesor.',
            'color': '#ff1515',
        },
        {
            'title': 'Caso sin actualizacion critica',
            'description': 'El estudiante Andres Perez no registra movimientos en el caso FAM-308 desde hace 7 dias. Se recomienda revisar el seguimiento para evitar retrasos en el proceso.',
            'color': '#eff043',
        },
    ]


def get_notifications_for_role(role):
    if role == UserRole.STUDENT:
        return get_student_notifications()
    if role == UserRole.TEACHER:
        return get_teacher_notifications()
    return []


def build_notification_center_items(notifications):
    items = []

    for index, notification in enumerate(notifications):
        color = notification['color'].lower()

        if color == '#ff1515':
            category = 'Alerta academica'
            accent = 'high'
        elif color == '#eff043':
            category = 'Recordatorio'
            accent = 'warning'
        else:
            category = 'Nuevo caso asignado'
            accent = 'brand'

        items.append({
            'category': category,
            'title': notification['title'],
            'description': notification['description'],
            'time': f'Notificacion {index + 1}',
            'status': 'No leida' if index < 2 else 'Leida',
            'accent': accent,
        })

    return items


def build_notification_summary_cards(notification_items):
    counts = {
        'Alerta academica': 0,
        'Nuevo caso asignado': 0,
        'Recordatorio': 0,
    }

    for item in notification_items:
        if item['category'] in counts:
            counts[item['category']] += 1

    return [
        {'label': 'Alertas academicas', 'count': counts['Alerta academica'], 'tone': 'high'},
        {'label': 'Casos nuevos', 'count': counts['Nuevo caso asignado'], 'tone': 'brand'},
        {'label': 'Recordatorios', 'count': counts['Recordatorio'], 'tone': 'warning'},
    ]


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
    notifications = get_student_notifications()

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
    notifications = get_teacher_notifications()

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


@login_required(login_url='tasks:role_selection')
def notifications_center(request):
    role_profile = getattr(request.user, 'role_profile', None)
    role_name = role_profile.get_role_display() if role_profile else 'Usuario'
    current_role = role_profile.role if role_profile else None
    base_notifications = get_notifications_for_role(current_role)
    notification_items = build_notification_center_items(base_notifications)
    summary_cards = build_notification_summary_cards(notification_items)

    return render(request, 'notifications_center.html', {
        'role_name': role_name,
        'dashboard_url': 'tasks:student_dashboard' if current_role == UserRole.STUDENT else 'tasks:teacher_dashboard',
        'mock_notifications': notification_items,
        'summary_cards': summary_cards,
    })
