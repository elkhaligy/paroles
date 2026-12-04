from collections.abc import Callable

from paroles.domain.track import Track
from paroles.services.ports import MusicPlayer


class PlaybackService:
    """What the player is doing, and the two things a person can ask it to do.

    The blocs use this and never the player, so replacing the player stays in repositories.
    """

    def __init__(self, player: MusicPlayer):
        self._player = player

    @property
    def is_running(self) -> bool:
        return self._player.is_running

    @property
    def is_playing(self) -> bool:
        return self._player.is_playing

    @property
    def current_track(self) -> Track | None:
        return self._player.current_track

    @property
    def position_seconds(self) -> float:
        return self._player.position_seconds

    def subscribe(self, on_playback_changed: Callable[[], None]) -> None:
        self._player.subscribe(on_playback_changed)

    def toggle_playback(self) -> None:
        self._player.toggle_playback()

    def play_from(self, position_seconds: float) -> None:
        self._player.play_from(position_seconds)