import unittest
from unittest.mock import patch

from paroles.domain.lyrics import LyricLine
from paroles.domain.track import Track
from paroles.repositories import lrclib_library
from paroles.repositories.lrc_parser import parse_lrc
from paroles.repositories.lrclib_library import LrclibLibrary, candidate_from_record


class LrcParserTests(unittest.TestCase):
    def test_tags_gaps_and_repeated_lines(self):
        lrc_text = "[ar:X]\n[00:10.50] Un\n[01:00.00][00:05.00]Deux\n[00:12.00]"
        self.assertEqual(parse_lrc(lrc_text), [
            LyricLine("Deux", 5), LyricLine("Un", 10.5), LyricLine("", 12), LyricLine("Deux", 60)])

    def test_word_times_are_removed(self):
        self.assertEqual(parse_lrc("[00:01.00]<00:01.00>Un <00:01.50>deux"),
                         [LyricLine("Un deux", 1)])


class LrclibLibraryTests(unittest.TestCase):
    def test_record_with_only_timed_lyrics_also_works_untimed(self):
        candidate = candidate_from_record({"trackName": "Un", "artistName": "Moi",
                                           "duration": 100, "syncedLyrics": "[00:01.00] La"})
        self.assertEqual(candidate.timed_lyrics.lines, (LyricLine("La", 1),))
        self.assertEqual(candidate.untimed_lyrics.lines, (LyricLine("La"),))

    def test_instrumental_record_has_no_lyrics(self):
        candidate = candidate_from_record({"trackName": "Un", "plainLyrics": None})
        self.assertIsNone(candidate.timed_lyrics)
        self.assertIsNone(candidate.untimed_lyrics)

    def test_missing_song(self):
        with patch.object(lrclib_library, "request_json", return_value=None):
            library = LrclibLibrary()
            self.assertIsNone(library.find_exact(Track("id", "Un", "Moi")))
            self.assertEqual(library.search("Un", "Moi"), [])
