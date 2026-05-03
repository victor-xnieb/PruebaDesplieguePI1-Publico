from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import InternalUserRegistrationForm, PersonalDataUpdateForm
from .models import Student, UserRole
from .services.academic_alert_service import validate_deadline_alerts
from .services.notifications_center_service import (
    ALLOWED_FILTERS,
    FILTER_ALL,
    build_notification_summary_cards,
    filter_notification_items,
    get_dashboard_notifications_for_user,
    get_notification_item_for_user,
    get_notification_items_for_user,
)


def get_student_notifications():
    return [
        {
            'id': 1,
            'title': 'CJ-2026-184',
            'description': 'El caso CJ-2026-184 requiere una actuacion obligatoria antes del 18 de marzo de 2026',
            'color': '#ff1515',
            'generated_at': 'Hoy, 8:30 a. m.',
            'status': 'No leida',
            'category': 'Alerta academica',
            'subject': 'Caso disciplinario prioritario',
            'details': 'La coordinacion academica marco este caso como prioritario porque la fecha limite de respuesta esta proxima. Debes revisar la documentacion asociada, confirmar el estado actual del seguimiento y registrar una actuacion antes del vencimiento para evitar escalamiento.',
            'recommended_action': 'Ingresa al caso CJ-2026-184, valida los compromisos pendientes y registra una actualizacion formal hoy mismo.',
        },
        {
            'id': 2,
            'title': 'Actualizacion requerida en seguimiento academico',
            'description': 'Tienes una observacion sin atender en tu panel de seguimiento. Es necesario revisarla y dar respuesta cuanto antes para mantener al dia tu proceso y evitar consecuencias academicas.',
            'color': '#eff043',
            'generated_at': 'Hoy, 10:15 a. m.',
            'status': 'No leida',
            'category': 'Recordatorio',
            'subject': 'Seguimiento academico pendiente',
            'details': 'Se detecto una observacion pendiente de respuesta dentro de tu historial academico. La falta de atencion puede retrasar validaciones futuras y afectar el cierre oportuno del seguimiento.',
            'recommended_action': 'Abre tu panel de seguimiento, revisa la observacion mas reciente y deja una respuesta con el plan de accion correspondiente.',
        },
        {
            'id': 3,
            'title': 'Nuevo caso asignado',
            'description': 'Andres, un nuevo caso con codigo FAM-308 se te ha asignado. Revisa tu panel de casos para ver mas informacion sobre el.',
            'color': '#5b57ec',
            'generated_at': 'Ayer, 4:40 p. m.',
            'status': 'Leida',
            'category': 'Nuevo caso asignado',
            'subject': 'Asignacion reciente',
            'details': 'El sistema asigno el caso FAM-308 a tu bandeja para seguimiento inicial. Ya se registraron los datos base del caso y esta disponible para consulta con su historial preliminar.',
            'recommended_action': 'Consulta la informacion del caso FAM-308 y confirma los siguientes pasos de atencion dentro de tu plan de trabajo.',
        },
    ]


def get_teacher_notifications():
    return [
        {
            'id': 1,
            'title': 'Caso proximo a vencer',
            'description': 'El caso CJ-2026-184 asignado a Andres Zeng tiene una fecha limite dentro de las proximas 24 horas. Revisa el avance del caso y valida si se requiere intervencion o reasignacion.',
            'color': '#ff1515',
            'generated_at': 'Hoy, 7:50 a. m.',
            'status': 'No leida',
            'category': 'Alerta academica',
            'subject': 'Vencimiento critico de caso',
            'details': 'El caso CJ-2026-184 se encuentra dentro de la ventana critica previa al vencimiento y aun presenta actividades abiertas. Como profesor responsable, debes verificar el avance del estudiante y decidir si hace falta una intervencion inmediata.',
            'recommended_action': 'Revisa el historial del caso, confirma los entregables pendientes y define si mantienes la asignacion o realizas una reasignacion.',
        },
        {
            'id': 2,
            'title': 'Acumulacion de memos',
            'description': 'El estudiante Juan Torres alcanzo 3 memos disciplinarios. El sistema genero una alerta de sancion automatica y requiere revision del profesor.',
            'color': '#ff1515',
            'generated_at': 'Hoy, 11:05 a. m.',
            'status': 'No leida',
            'category': 'Alerta academica',
            'subject': 'Revision disciplinaria requerida',
            'details': 'La plataforma detecto que el estudiante Juan Torres supero el umbral configurado de memos disciplinarios. La alerta requiere validacion docente para confirmar si procede una sancion o si se debe complementar el contexto del caso.',
            'recommended_action': 'Ingresa al expediente disciplinario del estudiante, revisa los memos acumulados y registra una decision o comentario de seguimiento.',
        },
        {
            'id': 3,
            'title': 'Caso sin actualizacion critica',
            'description': 'El estudiante Andres Perez no registra movimientos en el caso FAM-308 desde hace 7 dias. Se recomienda revisar el seguimiento para evitar retrasos en el proceso.',
            'color': '#eff043',
            'generated_at': 'Ayer, 2:20 p. m.',
            'status': 'Leida',
            'category': 'Recordatorio',
            'subject': 'Seguimiento sin actividad',
            'details': 'El caso FAM-308 no presenta nuevas acciones registradas desde hace una semana. Aunque aun no esta vencido, el sistema lo destaca para evitar que el seguimiento quede estancado.',
            'recommended_action': 'Contacta al estudiante responsable, valida el motivo de la inactividad y deja una observacion con la fecha del proximo control.',
        },
    ]


def get_notifications_for_role(role):
    if role == UserRole.STUDENT:
        return get_student_notifications()
    if role == UserRole.TEACHER:
        return get_teacher_notifications()
    return []


def get_notification_status_session_key(role, user_id):
    return f'notification_status::{user_id}::{role}'


def get_notification_status_overrides(request, role):
    if request.user.is_anonymous or not role:
        return {}

    session_key = get_notification_status_session_key(role, request.user.id)
    return request.session.get(session_key, {})


def save_notification_status_override(request, role, notification_id, status):
    if request.user.is_anonymous or not role:
        return

    session_key = get_notification_status_session_key(role, request.user.id)
    overrides = request.session.get(session_key, {}).copy()
    overrides[str(notification_id)] = status
    request.session[session_key] = overrides
    request.session.modified = True


def apply_notification_status_overrides(notifications, overrides):
    enriched_notifications = []

    for notification in notifications:
        notification_item = notification.copy()
        override_status = overrides.get(str(notification_item['id']))

        if override_status in {'Leida', 'No leida'}:
            notification_item['status'] = override_status

        enriched_notifications.append(notification_item)

    return enriched_notifications


def build_notification_center_items(notifications):
    items = []

    for index, notification in enumerate(notifications):
        color = notification['color'].lower()

        category = notification.get('category')

        if category == 'Alerta academica':
            accent = 'high'
        elif category == 'Recordatorio':
            accent = 'warning'
        else:
            accent = 'brand'

        items.append({
            'id': notification['id'],
            'category': category,
            'title': notification['title'],
            'description': notification['description'],
            'time': notification.get('generated_at', f'Notificacion {index + 1}'),
            'status': notification.get('status', 'No leida' if index < 2 else 'Leida'),
            'accent': accent,
            'subject': notification.get('subject', ''),
            'details': notification.get('details', ''),
            'recommended_action': notification.get('recommended_action', ''),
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


def filter_notifications_by_status(notification_items, status_filter):
    if status_filter == 'unread':
        return [item for item in notification_items if item['status'] == 'No leida']
    if status_filter == 'read':
        return [item for item in notification_items if item['status'] == 'Leida']
    return notification_items


def get_notification_by_id(role, notification_id):
    notifications = get_notifications_for_role(role)

    for notification in notifications:
        if notification['id'] == notification_id:
            return notification

    return None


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
        UserRole.ADMIN: 'tasks:user_directory',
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
    validate_deadline_alerts()
    notifications = get_dashboard_notifications_for_user(request.user)

    services = [
        {'name': 'Revisar mis casos', 'color': '#4ec67d', 'url': reverse('tasks:student_case_panel')},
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
    validate_deadline_alerts()
    notifications = get_dashboard_notifications_for_user(request.user)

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
    validate_deadline_alerts()
    notification_items = get_notification_items_for_user(request.user)
    selected_filter = request.GET.get('filter', FILTER_ALL)

    if selected_filter not in ALLOWED_FILTERS:
        selected_filter = FILTER_ALL

    filtered_notifications = filter_notification_items(notification_items, selected_filter)
    summary_cards = build_notification_summary_cards(notification_items)

    return render(request, 'notifications_center.html', {
        'role_name': role_name,
        'dashboard_url': 'tasks:student_dashboard' if current_role == UserRole.STUDENT else 'tasks:teacher_dashboard',
        'current_role': current_role,
        'notifications': filtered_notifications,
        'summary_cards': summary_cards,
        'selected_filter': selected_filter,
    })


@login_required(login_url='tasks:role_selection')
def notification_detail(request, notification_id):
    role_profile = getattr(request.user, 'role_profile', None)
    role_name = role_profile.get_role_display() if role_profile else 'Usuario'
    current_role = role_profile.role if role_profile else None
    source_filter = request.GET.get('filter', FILTER_ALL)
    validate_deadline_alerts()
    notification = get_notification_item_for_user(request.user, notification_id)

    if notification is None:
        return redirect('tasks:notifications_center')

    return render(request, 'notification_detail.html', {
        'role_name': role_name,
        'dashboard_url': 'tasks:student_dashboard' if current_role == UserRole.STUDENT else 'tasks:teacher_dashboard',
        'current_role': current_role,
        'notification': notification,
        'source_filter': source_filter if source_filter in ALLOWED_FILTERS else FILTER_ALL,
    })


def _get_role_profile(user):
    return getattr(user, "role_profile", None)


def _is_user_management_authorized(user):
    role_profile = _get_role_profile(user)
    return role_profile is not None and role_profile.role in {UserRole.ADMIN, UserRole.TEACHER}


def _can_edit_target_user(request_user, target_user):
    role_profile = _get_role_profile(request_user)
    if role_profile is None:
        return False
    if role_profile.role == UserRole.ADMIN:
        return True
    if role_profile.role == UserRole.TEACHER:
        return hasattr(target_user, "student_profile")
    return False


def _is_internal_user_registration_authorized(user):
    role_profile = _get_role_profile(user)
    return role_profile is not None and role_profile.role == UserRole.ADMIN


def _build_user_context(target_user):
    role_profile = getattr(target_user, "role_profile", None)
    student_profile = getattr(target_user, "student_profile", None)
    full_name = (
        f"{target_user.first_name} {target_user.last_name}".strip()
        or getattr(student_profile, "name", "")
        or target_user.username
    )

    return {
        "id": target_user.id,
        "username": target_user.username,
        "full_name": full_name,
        "role": role_profile.get_role_display() if role_profile else "Sin rol",
        "document": student_profile.code if student_profile else f"Usuario {target_user.username}",
        "status": "Activo" if target_user.is_active else "Inactivo",
        "created_at": target_user.date_joined.strftime("%d/%m/%Y"),
        "student_profile": student_profile,
    }


def _render_user_management_denied(request, target_user=None, status=403):
    user_context = _build_user_context(target_user) if target_user else None
    return render(
        request,
        "user_personal_data_update.html",
        {
            "page_title": "Actualizacion de datos personales",
            "is_denied": True,
            "success_message": "",
            "form": None,
            "user_context": user_context,
            "allowed_roles_note": "",
            "back_url": reverse("tasks:teacher_dashboard"),
            "back_label": "Volver al menu principal",
        },
        status=status,
    )


@login_required(login_url="tasks:role_selection")
def user_directory(request):
    if not _is_user_management_authorized(request.user):
        return render(
            request,
            "user_directory.html",
            {
                "page_title": "Gestion de usuarios",
                "is_denied": True,
                "permission_error": "No tienes permisos suficientes para gestionar usuarios.",
            "users": [],
            "role_name": "Consulta",
            "back_url": reverse("tasks:role_selection"),
            "back_label": "Volver al inicio",
            "can_register_internal_user": False,
            },
            status=403,
        )

    role_profile = _get_role_profile(request.user)
    users = (
        get_user_model()
        .objects.select_related("role_profile", "student_profile")
        .order_by("first_name", "last_name", "username")
    )

    if role_profile.role == UserRole.TEACHER:
        users = users.filter(role_profile__role=UserRole.STUDENT, student_profile__isnull=False)

    users_context = []
    for target_user in users:
        target_context = _build_user_context(target_user)
        student_profile = target_context["student_profile"]
        users_context.append(
            {
                "id": target_user.id,
                "username": target_user.username,
                "full_name": target_context["full_name"],
                "role": target_context["role"],
                "status": target_context["status"],
                "document": target_context["document"],
                "program": student_profile.program if student_profile else "N/A",
                "email": target_user.email,
            }
        )

    return render(
        request,
        "user_directory.html",
        {
            "page_title": "Gestion de usuarios",
            "is_denied": False,
            "permission_error": "",
            "users": users_context,
            "role_name": "Administrador" if role_profile.role == UserRole.ADMIN else "Profesor",
            "back_url": reverse("tasks:teacher_dashboard")
            if role_profile.role == UserRole.TEACHER
            else reverse("tasks:role_selection"),
            "back_label": "Volver al menu principal"
            if role_profile.role == UserRole.TEACHER
            else "Volver al inicio",
            "can_register_internal_user": role_profile.role == UserRole.ADMIN,
        },
    )


@login_required(login_url="tasks:role_selection")
def internal_user_register(request):
    role_profile = _get_role_profile(request.user)
    role_name = role_profile.get_role_display() if role_profile else "Consulta"

    if not _is_internal_user_registration_authorized(request.user):
        return render(
            request,
            "internal_user_register.html",
            {
                "page_title": "Registrar usuario interno",
                "form": None,
                "success_message": "",
                "permission_error": (
                    "No tienes permisos suficientes para registrar usuarios internos."
                ),
                "role_name": role_name,
                "back_url": reverse("tasks:user_directory"),
                "back_label": "Volver al directorio de usuarios",
            },
            status=403,
        )

    success_message = ""
    if request.method == "POST":
        form = InternalUserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            success_message = (
                f"El usuario {user.username} fue creado correctamente con el rol "
                f"{user.role_profile.get_role_display()}."
            )
            form = InternalUserRegistrationForm()
    else:
        form = InternalUserRegistrationForm()

    return render(
        request,
        "internal_user_register.html",
        {
            "page_title": "Registrar usuario interno",
            "form": form,
            "success_message": success_message,
            "permission_error": "",
            "role_name": "Administrador",
            "back_url": reverse("tasks:user_directory"),
            "back_label": "Volver al directorio de usuarios",
        },
    )


@login_required(login_url="tasks:role_selection")
def personal_data_update_view(request, user_id):
    target_user = get_object_or_404(
        get_user_model().objects.select_related("role_profile", "student_profile"),
        pk=user_id,
    )

    if not _can_edit_target_user(request.user, target_user):
        return _render_user_management_denied(request, target_user=target_user, status=403)

    student_profile = getattr(target_user, "student_profile", None)
    if request.method == "POST":
        form = PersonalDataUpdateForm(
            request.POST,
            target_user=target_user,
            student_profile=student_profile,
        )
        if form.is_valid():
            form.save()
            return redirect(f"{reverse('tasks:personal_data_update', args=[target_user.id])}?updated=1")
    else:
        form = PersonalDataUpdateForm(
            target_user=target_user,
            student_profile=student_profile,
        )

    role_profile = _get_role_profile(request.user)
    return render(
        request,
        "user_personal_data_update.html",
        {
            "page_title": "Actualizacion de datos personales",
            "is_denied": False,
            "success_message": (
                "Los datos personales del usuario fueron actualizados correctamente."
                if request.GET.get("updated") == "1"
                else ""
            ),
            "form": form,
            "user_context": _build_user_context(target_user),
            "allowed_roles_note": "Puedes editar unicamente la informacion de contacto y ubicacion del usuario.",
            "back_url": reverse("tasks:user_directory"),
            "back_label": "Volver al directorio de usuarios",
            "role_name": "Administrador" if role_profile and role_profile.role == UserRole.ADMIN else "Profesor",
        },
    )
