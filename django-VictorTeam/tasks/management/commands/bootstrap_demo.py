from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from tasks.models import UserRole


class Command(BaseCommand):
    help = 'Crea usuarios locales de desarrollo con roles base para probar la aplicacion.'

    def handle(self, *args, **options):
        demo_users = [
            {
                'username': 'estudiante_demo',
                'password': 'Demo12345*',
                'first_name': 'Estudiante',
                'last_name': 'Demo',
                'role': UserRole.STUDENT,
                'is_staff': False,
                'is_superuser': False,
            },
            {
                'username': 'profesor_demo',
                'password': 'Demo12345*',
                'first_name': 'Profesor',
                'last_name': 'Demo',
                'role': UserRole.TEACHER,
                'is_staff': False,
                'is_superuser': False,
            },
            {
                'username': 'admin_demo',
                'password': 'Demo12345*',
                'first_name': 'Admin',
                'last_name': 'Demo',
                'role': UserRole.ADMIN,
                'is_staff': True,
                'is_superuser': True,
            },
        ]

        for user_data in demo_users:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults={
                    'first_name': user_data['first_name'],
                    'last_name': user_data['last_name'],
                    'is_staff': user_data['is_staff'],
                    'is_superuser': user_data['is_superuser'],
                },
            )

            if created:
                user.set_password(user_data['password'])
                user.save()
                self.stdout.write(self.style.SUCCESS(f"Usuario creado: {user.username}"))
            else:
                changed = False
                if user.first_name != user_data['first_name']:
                    user.first_name = user_data['first_name']
                    changed = True
                if user.last_name != user_data['last_name']:
                    user.last_name = user_data['last_name']
                    changed = True
                if user.is_staff != user_data['is_staff']:
                    user.is_staff = user_data['is_staff']
                    changed = True
                if user.is_superuser != user_data['is_superuser']:
                    user.is_superuser = user_data['is_superuser']
                    changed = True
                if changed:
                    user.save()
                user.set_password(user_data['password'])
                user.save()
                self.stdout.write(self.style.WARNING(f"Usuario actualizado: {user.username}"))

            UserRole.objects.update_or_create(
                user=user,
                defaults={'role': user_data['role']},
            )

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('Credenciales locales listas:'))
        self.stdout.write('  estudiante_demo / Demo12345*')
        self.stdout.write('  profesor_demo / Demo12345*')
        self.stdout.write('  admin_demo / Demo12345*')

