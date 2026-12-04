from dataclasses import replace

from paroles.services.background_lyrics_loader import BackgroundLyricsLoader
from paroles.services.loading_update import LoadingStep, LoadingUpdate
from paroles.services.playback_service import PlaybackService
from paroles.blocs.bloc import Bloc
from paroles.blocs.lyrics.lyrics_events import (LineSelected, LyricsEvent, LyricsUpdated,
                                         PositionChanged, RetryRequested, TrackChanged)
from paroles.blocs.lyrics.lyrics_state import LyricsState, LyricsStatus
from paroles.domain.lyrics import Lyrics
from paroles.domain.track import Track

_STATUS_WITHOUT_LYRICS = {
    LoadingStep.SEARCHING: LyricsStatus.SEARCHING,
    LoadingStep.NOT_FOUND: LyricsStatus.NOT_FOUND,
    LoadingStep.LIBRARY_UNAVAILABLE: LyricsStatus.LIBRARY_UNAVAILABLE,
}


class LyricsBloc(Bloc[LyricsEvent, LyricsState]):
    """Keeps the lyrics and the current line matched to the song that is playing."""

    def __init__(self, playback: PlaybackService, background_loader: BackgroundLyricsLoader):
        super().__init__(LyricsState(LyricsStatus.PLAYER_CLOSED))
        self._playback = playback
        self._background_loader = background_loader
        self._track: Track | None = None
        self._position_seconds = 0.0  # arrives as PositionChanged, never read from the player
        playback.subscribe(self._report_track)
        self._report_track()

    def _report_track(self) -> None:
        self.add(TrackChanged(self._playback.current_track, self._playback.is_running))

    def _handle_event(self, event: LyricsEvent) -> None:
        match event:
            case LineSelected(start_seconds):
                self._playback.play_from(start_seconds)
            case RetryRequested():
                self._load_lyrics()
            case TrackChanged(track, is_player_running):
                self._handle_track(track, is_player_running)
            case LyricsUpdated(update):
                self._handle_loading_update(update)
            case PositionChanged(position_seconds):
                self._handle_position(position_seconds)

    def _handle_track(self, track: Track | None, is_player_running: bool) -> None:
        if track and self._track and track.id == self._track.id:
            return  # only paused, resumed or moved within the same song
        self._track = track
        if track and not track.is_advertisement:
            # The previous state stays until the first update, so stored songs don't flicker.
            self._load_lyrics()
            return
        self._background_loader.cancel()
        self._emit(LyricsState(_status_without_song(track, is_player_running)))

    def _load_lyrics(self) -> None:
        if self._track:
            self._background_loader.start(
                self._track, on_update=lambda update: self.add(LyricsUpdated(update)))

    def _handle_loading_update(self, update: LoadingUpdate) -> None:
        if update.step in _STATUS_WITHOUT_LYRICS:
            self._emit(LyricsState(_STATUS_WITHOUT_LYRICS[update.step]))
            return
        self._emit(LyricsState(
            LyricsStatus.READY,
            update.lyrics,
            current_line_index=update.lyrics.line_index_at(self._position_seconds),
            has_translation_failed=update.step is LoadingStep.TRANSLATION_FAILED))

    def _handle_position(self, position_seconds: float) -> None:
        self._position_seconds = position_seconds
        lyrics: Lyrics | None = self.state.lyrics
        if lyrics:
            self._emit(replace(self.state,
                               current_line_index=lyrics.line_index_at(position_seconds)))


def _status_without_song(track: Track | None, is_player_running: bool) -> LyricsStatus:
    if not is_player_running:
        return LyricsStatus.PLAYER_CLOSED
    return LyricsStatus.ADVERTISEMENT if track else LyricsStatus.NOTHING_PLAYING
