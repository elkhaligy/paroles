"""What the app needs from the outside world. The repositories layer provides it."""
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

from paroles.domain.color_palette import Color
from paroles.domain.lyrics import Lyrics
from paroles.domain.song_matching import LyricsCandidate
from paroles.domain.track import Track


class ServiceUnavailable(Exception):
    """A service could not be reached or sent an unusable answer."""


@dataclass(frozen=True)
class TranslatedText:
    text: str
    source_language: str  # detected, such as "fr"


class MusicPlayer(Protocol):
    is_running: bool
    is_playing: bool
    current_track: Track | None
    position_seconds: float

    def subscribe(self, on_playback_changed: Callable[[], None]) -> None: ...
    def toggle_playback(self) -> None: ...
    def play_from(self, position_seconds: float) -> None: ...


class LyricsLibrary(Protocol):
    """Both methods may raise ServiceUnavailable."""

    def find_exact(self, track: Track) -> LyricsCandidate | None: ...
    def search(self, title: str, artist: str) -> list[LyricsCandidate]: ...


class TextTranslator(Protocol):
    """May raise ServiceUnavailable."""

    def translate(self, text: str, target_language: str) -> TranslatedText: ...


class LyricsStorage(Protocol):
    """Never raises: lyrics that can't be read or saved are simply not stored."""

    def load(self, track: Track) -> Lyrics | None: ...
    def save(self, track: Track, lyrics: Lyrics) -> None: ...


class CoverLibrary(Protocol):
    """May raise ServiceUnavailable."""

    def load(self, cover_url: str) -> bytes: ...


class ImageColorSampler(Protocol):
    """Reads colours evenly spread over an image. May raise ServiceUnavailable."""

    def sample(self, image_data: bytes) -> list[Color]: ...
