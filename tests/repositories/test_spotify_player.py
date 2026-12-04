import unittest

from paroles.domain.track import Track
from paroles.repositories.playback_clock import PlaybackClock
from paroles.repositories.spotify_player import track_from_metadata


class TrackFromMetadataTests(unittest.TestCase):
    def test_song(self):
        metadata = {"mpris:trackid": "/com/spotify/track/a", "mpris:length": 100_500_000,
                    "xesam:title": "Un", "xesam:artist": ["Moi", "Toi"], "xesam:album": "Album",
                    "mpris:artUrl": "https://example.org/cover"}
        self.assertEqual(track_from_metadata(metadata),
                         Track("/com/spotify/track/a", "Un", "Moi", "Album", 100.5,
                               cover_url="https://example.org/cover"))

    def test_advertisement_and_nothing_playing(self):
        advertisement = track_from_metadata({"mpris:trackid": "/com/spotify/ad/1"})
        self.assertTrue(advertisement.is_advertisement)
        self.assertIsNone(track_from_metadata({}))


class PlaybackClockTests(unittest.TestCase):
    def test_position_advances_only_while_running(self):
        now = 100.0
        clock = PlaybackClock(current_time=lambda: now)
        clock.set_position(10)
        now += 5
        self.assertEqual(clock.position_seconds, 10)
        clock.set_running(True)
        now += 5
        self.assertEqual(clock.position_seconds, 15)
        clock.set_running(False)
        now += 5
        self.assertEqual(clock.position_seconds, 15)
