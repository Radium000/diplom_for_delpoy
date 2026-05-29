from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management import BaseCommand, call_command

from apps.catalog.models import ContentItem


class Command(BaseCommand):
    help = "Loads the bundled demo fixture when the database is empty."

    def add_arguments(self, parser):
        parser.add_argument(
            "--force",
            action="store_true",
            help="Load fixture even when the database already contains data.",
        )

    def handle(self, *args, **options):
        user_count = get_user_model().objects.count()
        content_count = ContentItem.objects.count()

        if not options["force"] and (user_count > 0 or content_count > 0):
            self.stdout.write(
                self.style.WARNING(
                    f"Skipped demo fixture: database already has "
                    f"{user_count} user(s) and {content_count} content item(s)."
                )
            )
            return

        fixture_path = Path(__file__).resolve().parents[4] / "fixtures" / "demo_data.json"
        if not fixture_path.exists():
            raise FileNotFoundError(f"Demo fixture not found: {fixture_path}")

        call_command("loaddata", str(fixture_path))
        self.stdout.write(self.style.SUCCESS("Demo fixture loaded."))
