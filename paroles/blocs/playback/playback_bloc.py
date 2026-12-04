"""What the player is doing."""
from dataclasses import replace

from paroles.services.background_cover_loader import BackgroundCoverLoader
from paroles.services.playback_service import PlaybackService
from paroles.blocs.bloc import Bloc
from paroles.blocs.playback.playback_events import (CoverLoaded, PlaybackEvent, PlaybackToggled,
                                                    PlayerChanged, PositionChanged)
from paroles.blocs.playback.playback_state import PlaybackState
from paroles.domain.track import Track


class PlaybackBloc(Bloc[PlaybackEvent, PlaybackState]):
    """Knows what the player is doing and can pause or resume it."""

    def __init__(self, playback: PlaybackService, cover_loader: BackgroundCoverLoader):
        super().__init__(PlaybackState())
        self._playback = playback
        self._cover_loader = cover_loader
        playback.subscribe(self._report_player)
        self._report_player()

    def _report_player(self) -> None:
        self.add(PlayerChanged(self._playback.current_track, self._playback.is_playing,
                               self._playback.is_running))

    def _handle_event(self, event: PlaybackEvent) -> None:
        match event:
            case PlaybackToggled():
                self._playback.toggle_playback()  # the player reports back with PlayerChanged
            case PlayerChanged(track, is_playing, is_player_running):
                self._show_player(track, is_playing, is_player_running)
            case CoverLoaded(cover):
                self._emit(replace(self.state, cover=cover))
            case PositionChanged(position_seconds):
                self._emit(replace(self.state, elapsed_seconds=int(position_seconds)))

    def _show_player(self, track: Track | None, is_playing: bool, is_player_running: bool) -> None:
        previous = self.state
        is_same_song = (track is not None and previous.track is not None
                        and track.id == previous.track.id)
        self._emit(PlaybackState(
            track, is_playing, is_player_running,
            cover=previous.cover if track else None,
            elapsed_seconds=previous.elapsed_seconds if is_same_song else 0))
        if is_same_song and track.cover_url == previous.track.cover_url:
            return
        if track:
            self._cover_loader.start(track, lambda cover: self.add(CoverLoaded(cover)))
        else:
            self._cover_loader.cancel()
