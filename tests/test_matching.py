import unittest

from paroles.core.matching import clean_title, parse_lrc, pick, to_lyrics
from paroles.core.models import Track


class MatchingTests(unittest.TestCase):
    def test_lrc(self):
        self.assertEqual(
            parse_lrc("[ar:X]\n[00:10.50] Un\n[01:00.00][00:05.00]Deux\n[00:12.00]"),
            [(5, "Deux"), (10.5, "Un"), (12, ""), (60, "Deux")])

    def test_titles(self):
        self.assertEqual(clean_title("Chanson - Remastered 2011"), "Chanson")
        self.assertEqual(clean_title("Chanson (feat. Quelqu'un)"), "Chanson")
        self.assertEqual(clean_title("Chanson (Partie 2)"), "Chanson (Partie 2)")
        self.assertEqual(clean_title("Olivia - Alive"), "Olivia - Alive")

    def test_wrong_length_loses_timing(self):
        rec = {"duration": 200, "syncedLyrics": "[00:01.00] Un", "plainLyrics": "Un"}
        self.assertEqual(to_lyrics(rec, Track("1", "t", "a", duration=201)).times, [1])
        self.assertIsNone(to_lyrics(rec, Track("1", "t", "a", duration=230)).times)

    def test_pick_rejects_other_artist(self):
        rec = {"trackName": "Été", "artistName": "Zoé", "duration": 100, "plainLyrics": "Un"}
        self.assertIsNotNone(pick([rec], Track("1", "Ete", "Zoe", duration=100)))
        self.assertIsNone(pick([rec], Track("1", "Ete", "Paul", duration=100)))
