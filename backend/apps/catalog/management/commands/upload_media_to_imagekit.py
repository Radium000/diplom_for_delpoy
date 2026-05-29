from pathlib import Path
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.management import BaseCommand
from django.core.files.storage import default_storage


class Command(BaseCommand):
    help = "Uploads local demo media files to ImageKit preserving relative paths."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--limit", type=int, default=None)
        parser.add_argument("--start-at", type=int, default=1)
        parser.add_argument("--retries", type=int, default=5)
        parser.add_argument("--no-skip-existing", action="store_true")

    def handle(self, *args, **options):
        media_root = Path(settings.MEDIA_ROOT)
        if not media_root.exists():
            self.stdout.write(self.style.WARNING(f"Media directory does not exist: {media_root}"))
            return

        files = [path for path in media_root.rglob("*") if path.is_file()]
        if options["limit"] is not None:
            files = files[: options["limit"]]

        uploaded = 0
        skipped = 0
        failed = []
        total = len(files)
        start_at = max(options["start_at"], 1)
        for index, path in enumerate(files, start=1):
            if index < start_at:
                continue

            relative_path = path.relative_to(media_root).as_posix()
            if relative_path.startswith("_trash/"):
                continue

            if options["dry_run"]:
                self.stdout.write(f"[{index}/{total}] Would upload {path} as {relative_path}")
                continue

            if not options["no_skip_existing"] and self._remote_exists(relative_path):
                skipped += 1
                self.stdout.write(f"[{index}/{total}] Skipping existing {relative_path}")
                continue

            self.stdout.write(f"[{index}/{total}] Uploading {relative_path}")
            for attempt in range(1, options["retries"] + 1):
                try:
                    with path.open("rb") as file:
                        default_storage.save(relative_path, file)
                    uploaded += 1
                    break
                except Exception as error:
                    if attempt >= options["retries"]:
                        failed.append((relative_path, str(error)))
                        self.stderr.write(
                            self.style.ERROR(
                                f"Failed {relative_path}: {error}"
                            )
                        )
                        break
                    sleep(min(attempt * 2, 10))

        self.stdout.write(
            self.style.SUCCESS(f"Uploaded {uploaded} media file(s), skipped {skipped}.")
        )
        if failed:
            raise RuntimeError(f"Failed to upload {len(failed)} media file(s).")

    @staticmethod
    def _remote_exists(relative_path: str) -> bool:
        url = default_storage.url(relative_path)
        if not url.startswith(("http://", "https://")):
            return False

        request = Request(url, method="HEAD")
        try:
            with urlopen(request, timeout=8) as response:
                return 200 <= response.status < 400
        except HTTPError as error:
            return error.code not in {404, 410}
        except (TimeoutError, URLError):
            return False
