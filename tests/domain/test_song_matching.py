import unittest

from paroles.domain.lyrics import LyricLine, Lyrics
from paroles.domain.song_matching import (LyricsCandidate, choose_best_lyrics,
                                          remove_version_from_title, usable_lyrics)
from paroles.domain.track import Track

TIMED = Lyrics((LyricLine("Un", 1),))
UNTIMED = Lyrics((LyricLine("Un"),))
TRACK = Track("id", "Été", "Zoé", duration_seconds=200)


def candidate(title="Été", artist="Zoé", duration=200, timed=TIMED, untimed=UNTIMED):
    return LyricsCandidate(title, artist, duration, timed, untimed)


class SongMatchingTests(unittest.TestCase):
    def test_version_is_removed_from_title(self):
        self.assertEqual(remove_version_from_title("Chanson - Remastered 2011"), "Chanson")
        self.assertEqual(remove_version_from_title("Chanson (feat. Quelqu'un)"), "Chanson")
        self.assertEqual(remove_version_from_title("Chanson (Partie 2)"), "Chanson (Partie 2)")
        self.assertEqual(remove_version_from_title("Olivia - Alive"), "Olivia - Alive")

    def test_timing_is_used_only_for_the_same_duration(self):
        self.assertIs(usable_lyrics(candidate(duration=203), TRACK), TIMED)
        self.assertIs(usable_lyrics(candidate(duration=230), TRACK), UNTIMED)

    def test_accents_do_not_matter(self):
        self.assertIs(choose_best_lyrics([candidate("ete", "ZOE")], TRACK), TIMED)

    def test_other_songs_and_artists_are_ignored(self):
        others = [candidate(title="Hiver"), candidate(artist="Paul"), candidate(artist="")]
        self.assertIsNone(choose_best_lyrics(others, TRACK))

    def test_timed_lyrics_win_over_a_closer_duration(self):
        candidates = [candidate(timed=None), candidate(duration=202)]
        self.assertIs(choose_best_lyrics(candidates, TRACK), TIMED)

    def test_closest_duration_wins(self):
        closest = Lyrics((LyricLine("Deux", 2),))
        candidates = [candidate(duration=203), candidate(duration=201, timed=closest)]
        self.assertIs(choose_best_lyrics(candidates, TRACK), closest)
