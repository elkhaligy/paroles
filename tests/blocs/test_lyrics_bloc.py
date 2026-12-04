import unittest

from paroles.services.loading_update import LoadingStep, LoadingUpdate
from paroles.blocs.lyrics.lyrics_bloc import LyricsBloc
from paroles.blocs.lyrics.lyrics_events import (LineSelected, LyricsUpdated, PositionChanged,
                                         RetryRequested)
from paroles.blocs.lyrics.lyrics_state import LyricsState, LyricsStatus
from paroles.domain.lyrics import LyricLine, Lyrics
from paroles.domain.track import Track
from paroles.services.playback_service import PlaybackService
from tests.blocs.fake_player import FakePlayer

SONG = Track("song", "Un", "Moi")
OTHER_SONG = Track("other", "Deux", "Moi")
ADVERTISEMENT = Track("ad", "Pub", "", is_advertisement=True)
LYRICS = Lyrics((LyricLine("un", 5), LyricLine("deux", 10)))
TRANSLATED_LYRICS = LYRICS.with_translations(["one", "two"])


class FakeBackgroundLoader:
    def __init__(self):
        self.started_tracks = []
        self.cancel_count = 0

    def start(self, track, on_update):
        self.started_tracks.append(track)
        self.on_update = on_update

    def cancel(self):
        self.cancel_count += 1


class LyricsBlocTests(unittest.TestCase):
    def setUp(self):
        self.player, self.loader = FakePlayer(), FakeBackgroundLoader()
        self.bloc = LyricsBloc(PlaybackService(self.player), self.loader)

    def finish_step(self, step, lyrics=None):
        self.bloc.add(LyricsUpdated(LoadingUpdate(step, lyrics)))

    def test_song_is_loaded_once_even_when_paused(self):
        self.player.change(current_track=SONG, is_playing=True)
        self.player.change(is_playing=False)
        self.player.change(current_track=OTHER_SONG)
        self.assertEqual(self.loader.started_tracks, [SONG, OTHER_SONG])

    def test_statuses_without_a_song(self):
        self.assertEqual(self.bloc.state, LyricsState(LyricsStatus.NOTHING_PLAYING))
        self.player.change(current_track=ADVERTISEMENT)
        self.assertEqual(self.bloc.state, LyricsState(LyricsStatus.ADVERTISEMENT))
        self.player.change(current_track=None, is_running=False)
        self.assertEqual(self.bloc.state, LyricsState(LyricsStatus.PLAYER_CLOSED))
        self.assertEqual(self.loader.started_tracks, [])

    def test_lyrics_disappear_and_loading_stops_when_the_song_does(self):
        self.player.change(current_track=SONG)
        self.finish_step(LoadingStep.FOUND, LYRICS)
        cancel_count = self.loader.cancel_count
        self.player.change(current_track=None)
        self.assertIsNone(self.bloc.state.lyrics)
        self.assertEqual(self.loader.cancel_count, cancel_count + 1)

    def test_loader_updates_become_states(self):
        self.player.change(current_track=SONG)
        self.loader.on_update(LoadingUpdate(LoadingStep.SEARCHING))
        self.assertEqual(self.bloc.state, LyricsState(LyricsStatus.SEARCHING))
        self.finish_step(LoadingStep.NOT_FOUND)
        self.assertEqual(self.bloc.state, LyricsState(LyricsStatus.NOT_FOUND))
        self.finish_step(LoadingStep.LIBRARY_UNAVAILABLE)
        self.assertEqual(self.bloc.state, LyricsState(LyricsStatus.LIBRARY_UNAVAILABLE))

    def test_lyrics_found_mid_song_start_at_the_current_line(self):
        self.player.change(current_track=SONG)
        self.bloc.add(PositionChanged(12))
        self.finish_step(LoadingStep.FOUND, LYRICS)
        self.assertEqual(self.bloc.state, LyricsState(LyricsStatus.READY, LYRICS, 1))

    def test_the_position_comes_from_events_not_from_the_player(self):
        self.player.change(current_track=SONG, position_seconds=12)
        self.bloc.add(PositionChanged(6))
        self.finish_step(LoadingStep.FOUND, LYRICS)
        self.assertEqual(self.bloc.state.current_line_index, 0)

    def test_failed_translation_keeps_the_lyrics_and_can_be_retried(self):
        self.player.change(current_track=SONG)
        self.finish_step(LoadingStep.TRANSLATION_FAILED, LYRICS)
        self.assertTrue(self.bloc.state.has_translation_failed)
        self.assertEqual(self.bloc.state.lyrics, LYRICS)

        self.bloc.add(RetryRequested())
        self.assertEqual(self.loader.started_tracks, [SONG, SONG])
        self.finish_step(LoadingStep.TRANSLATED, TRANSLATED_LYRICS)
        self.assertEqual(self.bloc.state, LyricsState(LyricsStatus.READY, TRANSLATED_LYRICS))

    def test_state_changes_only_when_the_line_does(self):
        self.player.change(current_track=SONG)
        self.finish_step(LoadingStep.FOUND, LYRICS)
        line_indexes = []
        self.bloc.subscribe(lambda state: line_indexes.append(state.current_line_index))
        for position_seconds in (1, 5, 5.1, 9.9, 10, 5):
            self.bloc.add(PositionChanged(position_seconds))
        self.assertEqual(line_indexes, [None, 0, 1, 0])

    def test_position_without_lyrics_changes_nothing(self):
        state = self.bloc.state
        self.bloc.add(PositionChanged(5))
        self.assertEqual(self.bloc.state, state)

    def test_selected_line_is_played(self):
        self.bloc.add(LineSelected(12.5))
        self.assertEqual(self.player.commands, [("play_from", 12.5)])
