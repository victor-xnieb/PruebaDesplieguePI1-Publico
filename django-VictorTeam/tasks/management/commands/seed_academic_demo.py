from django.core.management.base import BaseCommand
from tasks.services.academic_alert_service import validate_deadline_alerts
from tasks.services.demo_data_service import ensure_academic_demo_data


class Command(BaseCommand):
    help = "Create or refresh demo data for the academic case history module."

    def handle(self, *args, **options):
        demo_data = ensure_academic_demo_data(force_refresh=True)
        alerts = validate_deadline_alerts()

        self.stdout.write(self.style.SUCCESS("Demo academic data created successfully."))
        self.stdout.write(self.style.SUCCESS(f"Academic alerts generated: {len(alerts)}"))
        self.stdout.write("Login professor demo: profesor.demo / Demo12345*")
        self.stdout.write("Login professor demo 2: profesora.demo / Demo12345*")
        self.stdout.write("Login student demo: estudiante_demo / Demo12345*")
        for academic_case in demo_data["cases"]:
            self.stdout.write(f"Case detail URL: /cases/{academic_case.code}/")
        self.stdout.write("Professor dashboard URL: /professor/dashboard/")
        self.stdout.write("Student metrics URL: /students/metrics/")
        self.stdout.write("Case notifications URL: /academic/notifications/")
        self.stdout.write("Academic alerts URL: /academic/alerts/")
