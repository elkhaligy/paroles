from dataclasses import dataclass


@dataclass
class Track:
    id: str
    title: str
    artist: str
    album: str = ""
    duration: float = 0  # seconds

    @property
    def is_ad(self):
        return "/ad/" in self.id


@dataclass
class Lyrics:
    lines: list[str]  # original text; "" marks an instrumental gap
    times: list[float] | None = None  # seconds per line, or None when unsynced
    english: list[str] | None = None  # None until translated


class ServiceError(Exception):
    """An outside service failed or sent something unusable."""
