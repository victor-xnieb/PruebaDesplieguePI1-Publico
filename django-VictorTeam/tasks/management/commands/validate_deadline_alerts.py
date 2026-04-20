from django.core.management.base import BaseCommand

from tasks.services.academic_alert_service import validate_deadline_alerts


class Command(BaseCommand):
    help = "Generate academic alerts for upcoming and overdue case deadlines."

    def add_arguments(self, parser):
        parser.add_argument(
            "--window-days",
            type=int,
            default=3,
            help="Number of days used to detect upcoming deadlines.",
        )

    def handle(self, *args, **options):
        alerts = validate_deadline_alerts(upcoming_window_days=options["window_days"])
        self.stdout.write(
            self.style.SUCCESS(f"Academic deadline alerts generated: {len(alerts)}")
        )
