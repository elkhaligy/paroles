from dataclasses import dataclass

from paroles.application.loading_update import LoadingUpdate
from paroles.domain.track import Track


@dataclass(frozen=True)
class LineSelected:
    """The user chose a line to play the song from."""
    start_seconds: float


@dataclass(frozen=True)
class RetryRequested:
    """The user wants to try again after a failure."""


@dataclass(frozen=True)
class TrackChanged:
    """The player may have a different track. Also sent when it only paused or resumed."""
    track: Track | None
    is_player_running: bool


@dataclass(frozen=True)
class LyricsUpdated:
    """Loading the lyrics reached its next step."""
    update: LoadingUpdate


@dataclass(frozen=True)
class PositionChanged:
    """The song moved on. Sent several times a second."""
    position_seconds: float


LyricsEvent = LineSelected | RetryRequested | TrackChanged | LyricsUpdated | PositionChanged
