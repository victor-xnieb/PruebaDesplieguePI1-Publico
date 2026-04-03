from django.test import TestCase
from django.urls import reverse
from .models import Student

class StudentTest(TestCase):

    def test_register_student_success(self):
        response = self.client.post(reverse('register_student'), {
            'name': 'Juan',
            'code': '123',
            'program': 'Derecho',
            'academic_load': 3
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Student.objects.count(), 1)

    def test_register_student_fail_missing_fields(self):
        response = self.client.post(reverse('register_student'), {
            'name': '',
            'code': '',
            'program': '',
            'academic_load': ''
        })

        self.assertEqual(Student.objects.count(), 0)

    def test_register_student_duplicate_code(self):
        Student.objects.create(
            name='Juan',
            code='123',
            program='Derecho',
            academic_load=3
        )

        self.client.post(reverse('register_student'), {
            'name': 'Pedro',
            'code': '123',
            'program': 'Derecho',
            'academic_load': 2
        })

        self.assertEqual(Student.objects.count(), 1)