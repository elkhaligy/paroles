import unittest

from paroles.domain.lyrics import LyricLine, Lyrics

TIMED_LYRICS = Lyrics((LyricLine("Un", 5), LyricLine("Deux", 10)))


class LyricsTests(unittest.TestCase):
    def test_line_at_a_position(self):
        self.assertIsNone(TIMED_LYRICS.line_index_at(4.9))
        self.assertEqual(TIMED_LYRICS.line_index_at(5), 0)
        self.assertEqual(TIMED_LYRICS.line_index_at(99), 1)

    def test_untimed_lyrics_have_no_current_line(self):
        self.assertIsNone(Lyrics((LyricLine("Un"),)).line_index_at(5))

    def test_translations_keep_text_and_timing(self):
        translated = TIMED_LYRICS.with_translations(["One", "Two"])
        self.assertTrue(translated.is_translated)
        self.assertEqual(translated.lines[1], LyricLine("Deux", 10, "Two"))

    def test_every_line_needs_a_translation(self):
        with self.assertRaises(ValueError):
            TIMED_LYRICS.with_translations(["One"])

    def test_same_original_ignores_translations_only(self):
        translated = TIMED_LYRICS.with_translations(["One", "Two"])
        self.assertTrue(translated.has_same_original_as(TIMED_LYRICS))
        self.assertFalse(Lyrics((LyricLine("Un", 5),)).has_same_original_as(TIMED_LYRICS))
