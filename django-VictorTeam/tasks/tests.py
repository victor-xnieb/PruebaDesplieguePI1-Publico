from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import UserRole


class AccessControlTest(TestCase):
    def setUp(self):
        self.student_user = User.objects.create_user(
            username='estudiante1',
            password='clave123'
        )
        UserRole.objects.create(user=self.student_user, role=UserRole.STUDENT)

        self.admin_user = User.objects.create_user(
            username='admin1',
            password='admin123'
        )
        UserRole.objects.create(user=self.admin_user, role=UserRole.ADMIN)

    def test_role_selection_page_renders(self):
        response = self.client.get(reverse('role_selection'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Selecciona tu perfil')
        self.assertContains(response, 'Estudiante')
        self.assertContains(response, 'Profesor')
        self.assertContains(response, 'Administrador')

    def test_selecting_role_redirects_to_login(self):
        response = self.client.post(reverse('role_selection'), {
            'role': UserRole.STUDENT
        })

        self.assertRedirects(response, reverse('role_login'))
        self.assertEqual(self.client.session['selected_role'], UserRole.STUDENT)

    def test_login_page_requires_role_selection(self):
        response = self.client.get(reverse('role_login'))

        self.assertRedirects(response, reverse('role_selection'))

    def test_login_success_with_matching_role(self):
        session = self.client.session
        session['selected_role'] = UserRole.STUDENT
        session.save()

        response = self.client.post(reverse('role_login'), {
            'username': 'estudiante1',
            'password': 'clave123'
        })

        self.assertRedirects(
            response,
            reverse('access_success'),
            fetch_redirect_response=False,
        )
        self.assertEqual(int(self.client.session['_auth_user_id']), self.student_user.id)

    def test_login_fails_when_user_does_not_exist(self):
        session = self.client.session
        session['selected_role'] = UserRole.STUDENT
        session.save()

        response = self.client.post(reverse('role_login'), {
            'username': 'no_existe',
            'password': 'clave123'
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'El usuario no existe.')

    def test_login_fails_when_password_is_incorrect(self):
        session = self.client.session
        session['selected_role'] = UserRole.STUDENT
        session.save()

        response = self.client.post(reverse('role_login'), {
            'username': 'estudiante1',
            'password': 'incorrecta'
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'La contrasena es incorrecta.')

    def test_login_fails_when_role_does_not_match(self):
        session = self.client.session
        session['selected_role'] = UserRole.ADMIN
        session.save()

        response = self.client.post(reverse('role_login'), {
            'username': 'estudiante1',
            'password': 'clave123'
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Este usuario no tiene permisos para ingresar con el rol seleccionado.')
