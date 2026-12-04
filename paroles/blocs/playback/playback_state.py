from dataclasses import dataclass

from paroles.domain.album_cover import AlbumCover
from paroles.domain.track import Track


@dataclass(frozen=True)
class PlaybackState:
    track: Track | None = None
    is_playing: bool = False
    is_player_running: bool = False
    cover: AlbumCover | None = None  # the previous one until the new song's cover is loaded
    elapsed_seconds: int = 0  # whole seconds, so the state changes once a second at most
