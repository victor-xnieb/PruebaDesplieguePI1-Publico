from django.shortcuts import render, redirect
from django.db import IntegrityError, transaction
from .models import Student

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

def success(request):
    return render(request, 'success.html')
