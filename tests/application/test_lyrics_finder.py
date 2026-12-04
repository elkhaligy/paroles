import unittest

from paroles.application.lyrics_finder import LyricsFinder
from paroles.domain.lyrics import LyricLine, Lyrics
from paroles.domain.song_matching import LyricsCandidate
from paroles.domain.track import Track

TRACK = Track("id", "Un - Remastered", "Moi", duration_seconds=100)
TIMED = LyricsCandidate("Un", "Moi", 100, Lyrics((LyricLine("La", 1),)), None)
UNTIMED = LyricsCandidate("Un", "Moi", 100, None, Lyrics((LyricLine("La"),)))


class FakeLibrary:
    def __init__(self, exact=None, search_results=()):
        self.exact, self.search_results = exact, list(search_results)
        self.searches = []

    def find_exact(self, track):
        return self.exact

    def search(self, title, artist):
        self.searches.append((title, artist))
        return self.search_results


class LyricsFinderTests(unittest.TestCase):
    def test_exact_timed_lyrics_need_no_search(self):
        library = FakeLibrary(exact=TIMED)
        self.assertEqual(LyricsFinder(library).find(TRACK), TIMED.timed_lyrics)
        self.assertEqual(library.searches, [])

    def test_search_supplies_missing_timing(self):
        library = FakeLibrary(exact=UNTIMED, search_results=[TIMED])
        self.assertEqual(LyricsFinder(library).find(TRACK), TIMED.timed_lyrics)
        self.assertEqual(library.searches, [("Un", "Moi")])

    def test_exact_untimed_lyrics_are_kept_when_search_has_no_timing(self):
        self.assertEqual(LyricsFinder(FakeLibrary(exact=UNTIMED)).find(TRACK),
                         UNTIMED.untimed_lyrics)

    def test_nothing_found(self):
        self.assertIsNone(LyricsFinder(FakeLibrary()).find(TRACK))
