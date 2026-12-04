import unittest

from paroles.application.lyrics_loader import LyricsLoader
from paroles.application.loading_update import LoadingStep
from paroles.application.ports import ServiceUnavailable
from paroles.domain.lyrics import LyricLine, Lyrics
from paroles.domain.track import Track

TRACK = Track("id", "Un", "Moi")
LYRICS = Lyrics((LyricLine("un"),))
TRANSLATED_LYRICS = LYRICS.with_translations(["one"])


class FakeStorage:
    def __init__(self, lyrics=None):
        self.lyrics = lyrics

    def load(self, track):
        return self.lyrics

    def save(self, track, lyrics):
        self.lyrics = lyrics


class FakeStep:
    """Stands in for the finder and the translator. Counts calls; an exception is raised."""

    def __init__(self, result):
        self.result, self.calls = result, 0

    def find(self, _input):
        self.calls += 1
        if isinstance(self.result, Exception):
            raise self.result
        return self.result

    translate = find


class LyricsLoaderTests(unittest.TestCase):
    def setUp(self):
        self.storage = FakeStorage()
        self.finder = FakeStep(LYRICS)
        self.translator = FakeStep(TRANSLATED_LYRICS)

    def load_steps(self):
        loader = LyricsLoader(self.storage, self.finder, self.translator)
        return [update.step for update in loader.load(TRACK)]

    def test_new_song_is_found_translated_and_stored(self):
        self.assertEqual(self.load_steps(), [
            LoadingStep.SEARCHING, LoadingStep.FOUND, LoadingStep.TRANSLATED])
        self.assertEqual(self.storage.lyrics, TRANSLATED_LYRICS)

    def test_stored_song_uses_no_service(self):
        self.storage.lyrics = TRANSLATED_LYRICS
        self.assertEqual(self.load_steps(), [LoadingStep.FOUND])
        self.assertEqual((self.finder.calls, self.translator.calls), (0, 0))

    def test_failed_translation_can_be_retried_without_searching_again(self):
        self.translator.result = ServiceUnavailable()
        self.assertEqual(self.load_steps()[-1], LoadingStep.TRANSLATION_FAILED)
        self.translator.result = TRANSLATED_LYRICS
        self.assertEqual(self.load_steps(), [LoadingStep.FOUND, LoadingStep.TRANSLATED])
        self.assertEqual(self.finder.calls, 1)

    def test_missing_song(self):
        self.finder.result = None
        self.assertEqual(self.load_steps(), [LoadingStep.SEARCHING, LoadingStep.NOT_FOUND])

    def test_library_unavailable(self):
        self.finder.result = ServiceUnavailable()
        self.assertEqual(self.load_steps(),
                         [LoadingStep.SEARCHING, LoadingStep.LIBRARY_UNAVAILABLE])
