from dataclasses import dataclass

from paroles.domain.album_cover import AlbumCover
from paroles.domain.track import Track


@dataclass(frozen=True)
class PlaybackToggled:
    """The user pressed play or pause."""


@dataclass(frozen=True)
class PlayerChanged:
    """The player opened, closed, paused, resumed or changed songs."""
    track: Track | None
    is_playing: bool
    is_player_running: bool


@dataclass(frozen=True)
class CoverLoaded:
    """The search for the current song's cover ended."""
    cover: AlbumCover | None


@dataclass(frozen=True)
class PositionChanged:
    """The song moved on."""
    position_seconds: float


PlaybackEvent = PlaybackToggled | PlayerChanged | CoverLoaded | PositionChanged
