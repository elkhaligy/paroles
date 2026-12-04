"""What the player is doing."""
from dataclasses import replace

from paroles.application.background_cover_loader import BackgroundCoverLoader
from paroles.application.ports import MusicPlayer
from paroles.blocs.bloc import Bloc
from paroles.blocs.playback.playback_events import (CoverLoaded, PlaybackEvent, PlaybackToggled,
                                                    PlayerChanged, PositionChanged)
from paroles.blocs.playback.playback_state import PlaybackState
from paroles.domain.track import Track


class PlaybackBloc(Bloc[PlaybackEvent, PlaybackState]):
    """Knows what the player is doing and can pause or resume it."""

    def __init__(self, player: MusicPlayer, cover_loader: BackgroundCoverLoader):
        super().__init__(PlaybackState())
        self._player = player
        self._cover_loader = cover_loader
        player.subscribe(self._report_player)
        self._report_player()

    def _report_player(self) -> None:
        self.add(PlayerChanged(self._player.current_track, self._player.is_playing,
                               self._player.is_running))

    def _handle_event(self, event: PlaybackEvent) -> None:
        match event:
            case PlaybackToggled():
                self._player.toggle_playback()  # the player reports back with PlayerChanged
            case PlayerChanged(track, is_playing, is_player_running):
                self._show_player(track, is_playing, is_player_running)
            case CoverLoaded(cover):
                self._emit(replace(self.state, cover=cover))
            case PositionChanged(position_seconds):
                self._emit(replace(self.state, elapsed_seconds=int(position_seconds)))

    def _show_player(self, track: Track | None, is_playing: bool, is_player_running: bool) -> None:
        is_same_track = track == self.state.track
        self._emit(PlaybackState(
            track, is_playing, is_player_running,
            cover=self.state.cover if track else None,
            elapsed_seconds=self.state.elapsed_seconds if is_same_track else 0))
        if is_same_track:
            return
        if track:
            self._cover_loader.start(track, lambda cover: self.add(CoverLoaded(cover)))
        else:
            self._cover_loader.cancel()
