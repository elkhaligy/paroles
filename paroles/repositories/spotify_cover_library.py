import sys
from hashlib import sha256
from pathlib import Path

from paroles.services.ports import ServiceUnavailable
from paroles.repositories.web_request import request_bytes


class SpotifyCoverLibrary:
    """CoverLibrary that downloads covers from Spotify and keeps them in a folder."""

    def __init__(self, folder: Path):
        self._folder = folder

    def load(self, cover_url: str) -> bytes:
        if not cover_url.startswith("https://"):
            raise ServiceUnavailable("Not a web address")
        file = self._folder / sha256(cover_url.encode()).hexdigest()
        try:
            return file.read_bytes()
        except OSError:
            image_data = request_bytes(cover_url)
            self._save(file, image_data)
            return image_data

    def _save(self, file: Path, image_data: bytes) -> None:
        unfinished_file = file.with_suffix(".tmp")
        try:
            self._folder.mkdir(parents=True, exist_ok=True)
            unfinished_file.write_bytes(image_data)
            unfinished_file.replace(file)
        except OSError as error:
            print(f"Could not save cover: {error}", file=sys.stderr)
