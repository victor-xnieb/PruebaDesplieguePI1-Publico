from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from .models import Student

class StudentTest(TestCase):

    def test_register_student_success(self):
        pdf_file = SimpleUploadedFile("documento_juan.pdf", b"%PDF-1.4 ejemplo", content_type="application/pdf")
        response = self.client.post(reverse('register_student'), {
            'first_name': 'Juan',
            'last_name': 'Perez',
            'email': 'juan@example.com',
            'phone_number': '3001234567',
            'document_file': pdf_file,
            'eps': 'Sura',
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Student.objects.count(), 1)
        student = Student.objects.get()
        self.assertEqual(student.name, 'Juan Perez')
        self.assertEqual(student.code, 'documento_juan.pdf')
        self.assertEqual(student.program, 'Pendiente de asignacion')
        self.assertEqual(student.academic_load, 0)
        self.assertEqual(student.email, 'juan@example.com')
        self.assertEqual(student.phone_number, '3001234567')
        self.assertEqual(student.eps, 'Sura')
        self.assertIn('student_documents/', student.document_file.name)
        self.assertTrue(student.document_file.name.endswith('.pdf'))

    def test_register_student_fail_missing_fields(self):
        response = self.client.post(reverse('register_student'), {
            'first_name': '',
            'last_name': '',
            'email': '',
            'phone_number': '',
            'eps': '',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Completa todos los campos obligatorios para continuar.')
        self.assertEqual(Student.objects.count(), 0)

    def test_register_student_duplicate_code(self):
        Student.objects.create(
            name='Juan Perez',
            code='documento_juan.pdf',
            program='Pendiente de asignacion',
            academic_load=0,
            first_name='Juan',
            last_name='Perez',
            document_name='documento_juan.pdf',
            eps='Sura',
        )

        pdf_file = SimpleUploadedFile("documento_juan.pdf", b"%PDF-1.4 duplicado", content_type="application/pdf")
        self.client.post(reverse('register_student'), {
            'first_name': 'Pedro',
            'last_name': 'Lopez',
            'email': 'pedro@example.com',
            'phone_number': '3110000000',
            'document_file': pdf_file,
            'eps': 'Sura',
        })

        self.assertEqual(Student.objects.count(), 1)

    def test_success_page_shows_registered_student(self):
        pdf_file = SimpleUploadedFile("documento_luisa.pdf", b"%PDF-1.4 luisa", content_type="application/pdf")
        response = self.client.post(reverse('register_student'), {
            'first_name': 'Luisa',
            'last_name': 'Ramirez',
            'email': 'luisa@example.com',
            'phone_number': '3201234567',
            'document_file': pdf_file,
            'eps': 'Sanitas',
        })

        self.assertRedirects(response, reverse('success'), fetch_redirect_response=False)
        success_response = self.client.get(reverse('success'))
        self.assertContains(success_response, 'Luisa Ramirez')
        self.assertContains(success_response, 'Sanitas')
        self.assertContains(success_response, 'documento_luisa.pdf')

    def test_register_student_rejects_non_pdf_file(self):
        text_file = SimpleUploadedFile("documento.txt", b"texto plano", content_type="text/plain")

        response = self.client.post(reverse('register_student'), {
            'first_name': 'Luisa',
            'last_name': 'Ramirez',
            'email': 'luisa@example.com',
            'phone_number': '3201234567',
            'document_file': text_file,
            'eps': 'Sanitas',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'El documento debe cargarse en formato PDF.')
        self.assertEqual(Student.objects.count(), 0)
