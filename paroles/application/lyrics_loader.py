from collections.abc import Iterator

from paroles.application.lyrics_finder import LyricsFinder
from paroles.application.lyrics_translator import LyricsTranslator
from paroles.application.loading_update import LoadingStep, LoadingUpdate
from paroles.application.ports import LyricsStorage, ServiceUnavailable
from paroles.domain.track import Track


class LyricsLoader:
    """Track in, one update per completed step out: storage, then finding, then translating."""

    def __init__(self, storage: LyricsStorage, finder: LyricsFinder, translator: LyricsTranslator):
        self._storage = storage
        self._finder = finder
        self._translator = translator

    def load(self, track: Track) -> Iterator[LoadingUpdate]:
        lyrics = self._storage.load(track)
        if not lyrics:
            yield LoadingUpdate(LoadingStep.SEARCHING)
            try:
                lyrics = self._finder.find(track)
            except ServiceUnavailable:
                yield LoadingUpdate(LoadingStep.LIBRARY_UNAVAILABLE)
                return
            if not lyrics:
                yield LoadingUpdate(LoadingStep.NOT_FOUND)
                return
            self._storage.save(track, lyrics)
        yield LoadingUpdate(LoadingStep.FOUND, lyrics)

        if lyrics.is_translated:
            return
        try:
            translated_lyrics = self._translator.translate(lyrics)
        except ServiceUnavailable:
            yield LoadingUpdate(LoadingStep.TRANSLATION_FAILED, lyrics)
            return
        self._storage.save(track, translated_lyrics)
        yield LoadingUpdate(LoadingStep.TRANSLATED, translated_lyrics)
