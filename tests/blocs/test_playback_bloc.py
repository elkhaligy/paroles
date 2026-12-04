import unittest
from dataclasses import replace

from paroles.blocs.playback.playback_bloc import PlaybackBloc
from paroles.blocs.playback.playback_events import PlaybackToggled, PositionChanged
from paroles.blocs.playback.playback_state import PlaybackState
from paroles.domain.album_cover import AlbumCover
from paroles.domain.color_palette import DEFAULT_PALETTE
from paroles.domain.track import Track
from paroles.services.playback_service import PlaybackService
from tests.blocs.fake_player import FakePlayer

SONG = Track("song", "Un", "Moi")
NEXT_SONG = Track("next song", "Deux", "Moi")
COVER = AlbumCover(b"image", DEFAULT_PALETTE, brightness=0.5)


class FakeCoverLoader:
    def __init__(self):
        self.started_tracks = []
        self.is_cancelled = False

    def start(self, track, on_loaded):
        self.started_tracks.append(track)
        self.finish = on_loaded

    def cancel(self):
        self.is_cancelled = True


class PlaybackBlocTests(unittest.TestCase):
    def setUp(self):
        self.player = FakePlayer()
        self.cover_loader = FakeCoverLoader()
        self.bloc = PlaybackBloc(PlaybackService(self.player), self.cover_loader)
        self.states = []
        self.bloc.subscribe(self.states.append)

    def test_state_follows_the_player(self):
        self.player.change(current_track=SONG, is_playing=True)
        self.player.change(current_track=None, is_playing=False, is_running=False)
        self.assertEqual(self.states, [
            PlaybackState(None, is_playing=False, is_player_running=True),
            PlaybackState(SONG, is_playing=True, is_player_running=True),
            PlaybackState(None, is_playing=False, is_player_running=False)])

    def test_unchanged_state_is_not_sent_again(self):
        self.player.change()
        self.assertEqual(len(self.states), 1)

    def test_toggling_waits_for_the_player_to_confirm(self):
        self.bloc.add(PlaybackToggled())
        self.assertEqual(self.player.commands, ["toggle_playback"])
        self.assertFalse(self.bloc.state.is_playing)

    def test_cover_stays_until_the_next_one_is_loaded(self):
        self.player.change(current_track=SONG)
        self.cover_loader.finish(COVER)
        self.player.change(current_track=NEXT_SONG)
        self.assertEqual(self.bloc.state.cover, COVER)
        self.cover_loader.finish(None)
        self.assertIsNone(self.bloc.state.cover)

    def test_cover_is_loaded_once_per_song(self):
        self.player.change(current_track=SONG)
        self.player.change(is_playing=True)
        self.assertEqual(self.cover_loader.started_tracks, [SONG])

    def test_cover_disappears_with_the_song(self):
        self.player.change(current_track=SONG)
        self.cover_loader.finish(COVER)
        self.player.change(current_track=None)
        self.assertIsNone(self.bloc.state.cover)
        self.assertTrue(self.cover_loader.is_cancelled)

    def test_elapsed_time_changes_once_a_second_and_restarts_with_each_song(self):
        self.player.change(current_track=SONG)
        for position_seconds in (5.0, 5.1, 5.9, 6.0):
            self.bloc.add(PositionChanged(position_seconds))
        self.assertEqual([state.elapsed_seconds for state in self.states], [0, 0, 5, 6])
        self.player.change(is_playing=True)
        self.assertEqual(self.bloc.state.elapsed_seconds, 6)
        self.player.change(current_track=NEXT_SONG)
        self.assertEqual(self.bloc.state.elapsed_seconds, 0)

    def test_the_same_song_with_a_new_cover_address_keeps_its_time(self):
        self.player.change(current_track=SONG)
        self.bloc.add(PositionChanged(30.0))
        self.player.change(current_track=replace(SONG, cover_url="https://example.test/cover.jpg"))
        self.assertEqual(self.bloc.state.elapsed_seconds, 30)

    def test_a_new_cover_address_loads_the_cover_again(self):
        self.player.change(current_track=SONG)
        self.player.change(current_track=replace(SONG, cover_url="https://example.test/cover.jpg"))
        self.assertEqual([track.cover_url for track in self.cover_loader.started_tracks],
                         ["", "https://example.test/cover.jpg"])
