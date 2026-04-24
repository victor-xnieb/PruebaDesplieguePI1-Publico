from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import PersonalDataUpdateForm
from .models import Student, UserRole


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
    notifications = [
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
    notifications = [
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

    services = [
        {'name': 'Registrar estudiante', 'color': '#4ec67d', 'url': 'register_student'},
        {'name': 'Panel academico', 'color': '#000000', 'url': 'professor_dashboard'},
        {'name': 'Actualizar datos personales', 'color': '#5454e9', 'url': reverse('tasks:user_directory')},
        {'name': 'Registrar notas', 'color': '#d56a14', 'url': '#'},
        {'name': 'Crear observaciones', 'color': '#9747ff', 'url': '#'},
    ]

    return render(request, 'teacher_dashboard.html', {
        'notifications': notifications,
        'services': services,
        'role_name': 'Profesor',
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
