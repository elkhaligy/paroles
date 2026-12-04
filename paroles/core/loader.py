"""Load lyrics for a track: cache, then search, then translate."""
import threading
import time
from enum import Enum, auto
from typing import Protocol

from paroles.core.models import Lyrics, ServiceError, Track


class LyricsSource(Protocol):
    def find(self, track: Track) -> Lyrics | None: ...


class Translator(Protocol):
    def translate(self, lines: list[str]) -> list[str]:
        """One result per line; "" where no translation is needed."""


class Cache(Protocol):
    def load(self, track: Track) -> Lyrics | None: ...
    def save(self, track: Track, lyrics: Lyrics) -> None: ...


class Status(Enum):
    SEARCHING = auto()
    FOUND = auto()  # lyrics.english is still None if a translation is on its way
    TRANSLATED = auto()
    TRANSLATION_FAILED = auto()
    NOT_FOUND = auto()
    OFFLINE = auto()


def _in_thread(work):
    threading.Thread(target=work, daemon=True).start()


class LyricsLoader:
    """Reports progress through on_status(status, lyrics).

    Work happens off the main thread. `dispatch` must run a callback on the main
    thread; results for a track that has since been replaced are dropped there.
    """

    def __init__(self, source: LyricsSource, translator: Translator, cache: Cache,
                 dispatch, spawn=_in_thread, skip_delay=0.4):
        self.on_status = lambda status, lyrics: None
        self._source, self._translator, self._cache = source, translator, cache
        self._dispatch, self._spawn = dispatch, spawn
        self._skip_delay = skip_delay
        self._job = 0

    def load(self, track):
        self._job += 1
        job = self._job
        self.on_status(Status.SEARCHING, None)
        self._spawn(lambda: self._run(job, track))

    def cancel(self):
        self._job += 1

    def _report(self, job, status, lyrics=None):
        def deliver():
            if job == self._job:
                self.on_status(status, lyrics)
        self._dispatch(deliver)

    def _run(self, job, track):
        lyrics = self._cache.load(track)
        if not lyrics:
            time.sleep(self._skip_delay)  # no lookups while skipping through songs
            if job != self._job:
                return
            try:
                lyrics = self._source.find(track)
            except ServiceError:
                self._report(job, Status.OFFLINE)
                return
            if not lyrics:
                self._report(job, Status.NOT_FOUND)
                return
        if lyrics.english is not None:
            self._report(job, Status.FOUND, lyrics)
            return
        self._report(job, Status.FOUND, Lyrics(lyrics.lines, lyrics.times))
        try:
            lyrics.english = self._translator.translate(lyrics.lines)
        except ServiceError:
            self._report(job, Status.TRANSLATION_FAILED, lyrics)
        else:
            self._report(job, Status.TRANSLATED, lyrics)
        self._cache.save(track, lyrics)
