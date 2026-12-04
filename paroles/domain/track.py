from dataclasses import dataclass


@dataclass(frozen=True)
class Track:
    id: str
    title: str
    artist: str
    album: str = ""
    duration_seconds: float = 0
    is_advertisement: bool = False
    cover_url: str = ""
