from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import render, redirect

from .models import Student, UserRole

def register_student(request):
    error = None

    if request.method == 'POST':
        name = request.POST.get('name')
        code = request.POST.get('code')
        program = request.POST.get('program')
        academic_load = request.POST.get('academic_load')

        if name and code and program and academic_load:
            try:
                with transaction.atomic():
                   student = Student.objects.create(
                        name=name,
                        code=code,
                        program=program,
                        academic_load=academic_load
                    )
                return redirect('success')

            except IntegrityError:
                error = 'Ya existe un estudiante con ese código.'

    return render(request, 'register_student.html', {'error': error})


def role_selection(request):
    if request.method == 'POST':
        selected_role = request.POST.get('role')
        allowed_roles = {choice[0] for choice in UserRole.ROLE_CHOICES}

        if selected_role in allowed_roles:
            request.session['selected_role'] = selected_role
            return redirect('role_login')

    return render(request, 'role_selection.html', {
        'roles': UserRole.ROLE_CHOICES,
    })


def role_login(request):
    selected_role = request.session.get('selected_role')
    allowed_roles = dict(UserRole.ROLE_CHOICES)

    if selected_role not in allowed_roles:
        return redirect('role_selection')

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
                    return redirect('access_success')

    return render(request, 'role_login.html', {
        'selected_role': selected_role,
        'selected_role_label': allowed_roles[selected_role],
        'error': error,
    })


@login_required(login_url='role_selection')
def access_success(request):
    role_profile = getattr(request.user, 'role_profile', None)

    return render(request, 'access_success.html', {
        'user_role': role_profile.get_role_display() if role_profile else '',
    })


def success(request):
    return render(request, 'success.html')
