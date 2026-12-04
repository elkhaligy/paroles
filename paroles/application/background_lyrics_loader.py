from collections.abc import Callable

from paroles.application.latest_background_task import LatestBackgroundTask
from paroles.application.loading_update import LoadingStep, LoadingUpdate
from paroles.application.lyrics_loader import LyricsLoader
from paroles.domain.track import Track


class BackgroundLyricsLoader:
    """Runs LyricsLoader in the background for the latest track only."""

    def __init__(self, loader: LyricsLoader, task: LatestBackgroundTask[LoadingUpdate],
                 wait_before_searching: Callable[[], None]):
        self._loader = loader
        self._task = task
        self._wait_before_searching = wait_before_searching

    def start(self, track: Track, on_update: Callable[[LoadingUpdate], None]) -> None:
        self._task.start(self._loader.load(track), on_update, self._wait_if_searching)

    def cancel(self) -> None:
        self._task.cancel()

    def _wait_if_searching(self, update: LoadingUpdate) -> None:
        # Skipping quickly through songs should not send a request for each one.
        if update.step is LoadingStep.SEARCHING:
            self._wait_before_searching()
