from pathlib import PurePosixPath
from urllib.parse import quote

from django.conf import settings
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible


@deconstructible
class ImageKitStorage(Storage):
    """Minimal Django storage backend for ImageKit Media Library."""

    def __init__(self, url_endpoint=None, private_key=None):
        self.url_endpoint = (url_endpoint or settings.IMAGEKIT_URL_ENDPOINT).rstrip("/")
        self.private_key = private_key or settings.IMAGEKIT_PRIVATE_KEY

    def _open(self, name, mode="rb"):
        raise NotImplementedError("ImageKitStorage does not support opening remote files.")

    def _save(self, name, content):
        from imagekitio import ImageKit

        normalized_name = self._normalize_name(name)
        path = PurePosixPath(normalized_name)
        folder = "/" if str(path.parent) == "." else f"/{path.parent.as_posix()}"

        if hasattr(content, "seek"):
            content.seek(0)
        payload = content.read()
        if isinstance(payload, str):
            payload = payload.encode()

        imagekit = ImageKit(private_key=self.private_key)
        imagekit.files.upload(
            file=payload,
            file_name=path.name,
            folder=folder,
            overwrite_file=True,
            use_unique_file_name=False,
        )

        return normalized_name

    def exists(self, name):
        return False

    def delete(self, name):
        return None

    def url(self, name):
        normalized_name = self._normalize_name(name)
        return f"{self.url_endpoint}/{quote(normalized_name, safe='/')}"

    def size(self, name):
        return 0

    @staticmethod
    def _normalize_name(name):
        return str(PurePosixPath(str(name).replace("\\", "/"))).lstrip("/")
