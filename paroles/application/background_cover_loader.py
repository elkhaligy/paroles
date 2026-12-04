from collections.abc import Callable, Iterator

from paroles.application.cover_loader import CoverLoader
from paroles.application.latest_background_task import LatestBackgroundTask
from paroles.domain.album_cover import AlbumCover
from paroles.domain.track import Track


class BackgroundCoverLoader:
    """Runs CoverLoader in the background for the latest track only."""

    def __init__(self, loader: CoverLoader, task: LatestBackgroundTask[AlbumCover | None]):
        self._loader = loader
        self._task = task

    def start(self, track: Track, on_loaded: Callable[[AlbumCover | None], None]) -> None:
        self._task.start(self._load(track), on_loaded)

    def cancel(self) -> None:
        self._task.cancel()

    def _load(self, track: Track) -> Iterator[AlbumCover | None]:
        yield self._loader.load(track)
