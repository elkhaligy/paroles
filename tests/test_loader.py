import unittest

from paroles.core.loader import LyricsLoader, Status
from paroles.core.models import Lyrics, ServiceError, Track

TRACK = Track("1", "Un", "Moi")


class Fake:
    """Stands in for the source, translator and cache."""

    def __init__(self, lyrics=None, english=None, cached=None):
        self.lyrics, self.english, self.cached = lyrics, english, cached
        self.searches = 0

    def find(self, track):
        self.searches += 1
        if self.lyrics == "offline":
            raise ServiceError
        return self.lyrics

    def translate(self, lines):
        if self.english is None:
            raise ServiceError
        return self.english

    def load(self, track):
        return self.cached

    def save(self, track, lyrics):
        self.cached = lyrics


class LoaderTests(unittest.TestCase):
    def run_loader(self, fake):
        seen = []
        loader = LyricsLoader(fake, fake, fake, dispatch=lambda f: f(), spawn=lambda f: f(),
                              skip_delay=0)
        loader.on_status = lambda status, lyrics: seen.append(status)
        loader.load(TRACK)
        return seen

    def test_finds_translates_and_saves(self):
        fake = Fake(Lyrics(["un"]), ["one"])
        self.assertEqual(self.run_loader(fake),
                         [Status.SEARCHING, Status.FOUND, Status.TRANSLATED])
        self.assertEqual(fake.cached.english, ["one"])

    def test_cached_song_needs_no_search(self):
        fake = Fake(cached=Lyrics(["un"], None, ["one"]))
        self.assertEqual(self.run_loader(fake), [Status.SEARCHING, Status.FOUND])
        self.assertEqual(fake.searches, 0)

    def test_failed_translation_is_retried_from_cache(self):
        fake = Fake(Lyrics(["un"]))
        self.assertEqual(self.run_loader(fake)[-1], Status.TRANSLATION_FAILED)
        fake.english = ["one"]
        self.assertEqual(self.run_loader(fake)[-1], Status.TRANSLATED)
        self.assertEqual(fake.searches, 1)

    def test_missing_and_offline(self):
        self.assertEqual(self.run_loader(Fake())[-1], Status.NOT_FOUND)
        self.assertEqual(self.run_loader(Fake("offline"))[-1], Status.OFFLINE)

    def test_late_results_are_dropped(self):
        fake, seen, queue = Fake(Lyrics(["un"]), ["one"]), [], []
        loader = LyricsLoader(fake, fake, fake, dispatch=queue.append, spawn=lambda f: f(),
                              skip_delay=0)
        loader.on_status = lambda status, lyrics: seen.append(status)
        loader.load(TRACK)
        loader.cancel()
        for deliver in queue:
            deliver()
        self.assertEqual(seen, [Status.SEARCHING])
