import unittest

from paroles.domain.track import Track
from paroles.services.playback_service import PlaybackService
from tests.blocs.fake_player import FakePlayer

SONG = Track("song", "Un", "Moi")


class PlaybackServiceTests(unittest.TestCase):
    def setUp(self):
        self.player = FakePlayer()
        self.service = PlaybackService(self.player)

    def test_reports_what_the_player_is_doing(self):
        self.player.change(current_track=SONG, is_playing=True, is_running=True,
                           position_seconds=12.5)
        self.assertEqual(
            (self.service.current_track, self.service.is_playing,
             self.service.is_running, self.service.position_seconds),
            (SONG, True, True, 12.5))

    def test_commands_reach_the_player(self):
        self.service.toggle_playback()
        self.service.play_from(12.5)
        self.assertEqual(self.player.commands, ["toggle_playback", ("play_from", 12.5)])

    def test_reports_changes_to_the_player(self):
        notifications = []
        self.service.subscribe(lambda: notifications.append(True))
        self.player.change(is_playing=True)
        self.assertEqual(notifications, [True])