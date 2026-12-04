from dataclasses import dataclass
from enum import Enum, auto

from paroles.domain.lyrics import Lyrics


class LyricsStatus(Enum):
    PLAYER_CLOSED = auto()
    NOTHING_PLAYING = auto()
    ADVERTISEMENT = auto()
    SEARCHING = auto()
    NOT_FOUND = auto()
    LIBRARY_UNAVAILABLE = auto()
    READY = auto()


@dataclass(frozen=True)
class LyricsState:
    status: LyricsStatus
    lyrics: Lyrics | None = None  # set only when READY
    current_line_index: int | None = None
    has_translation_failed: bool = False
