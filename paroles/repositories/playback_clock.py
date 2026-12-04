import time
from collections.abc import Callable


class PlaybackClock:
    """Estimates the position in a song between the moments the player reports it."""

    def __init__(self, current_time: Callable[[], float] = time.monotonic):
        self._current_time = current_time
        self._is_running = False
        self._known_position = 0.0
        self._known_at = current_time()

    @property
    def position_seconds(self) -> float:
        if not self._is_running:
            return self._known_position
        return self._known_position + self._current_time() - self._known_at

    def set_position(self, position_seconds: float) -> None:
        self._known_position = position_seconds
        self._known_at = self._current_time()

    def set_running(self, is_running: bool) -> None:
        self.set_position(self.position_seconds)
        self._is_running = is_running
