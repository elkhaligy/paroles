from gi.repository import Adw, Gtk

from paroles.blocs.playback.playback_bloc import PlaybackBloc
from paroles.blocs.playback.playback_events import PlaybackToggled
from paroles.blocs.playback.playback_state import PlaybackState
from paroles.domain.album_cover import AlbumCover
from paroles.domain.color_palette import DEFAULT_PALETTE
from paroles.user_interface.playback.components.cover_backdrop import CoverBackdrop
from paroles.user_interface.playback.components.gradient_background import GradientBackground
from paroles.user_interface.playback.components.progress_border import ProgressBorder
from paroles.user_interface.playback.components.song_header import SongHeader


class PlaybackFrame(Adw.Bin):
    """Surrounds the app's content with the current song: cover, title bar and progress."""

    def __init__(self, bloc: PlaybackBloc):
        super().__init__()
        self._gradient = GradientBackground()
        self._cover_backdrop = CoverBackdrop()
        self._song_header = SongHeader(on_playback_toggled=lambda: bloc.add(PlaybackToggled()))
        self._progress_border = ProgressBorder()
        self._foreground = Adw.ToolbarView()
        self._foreground.add_top_bar(self._song_header)

        layers = Gtk.Overlay(child=self._gradient)
        for layer in (self._cover_backdrop, self._foreground, self._progress_border):
            layers.add_overlay(layer)
        layers.set_measure_overlay(self._foreground, True)
        self.set_child(layers)
        bloc.subscribe(self._show_state)

    def set_content(self, content: Gtk.Widget) -> None:
        self._foreground.set_content(content)

    def place_first_in_header(self, widget: Gtk.Widget) -> None:
        self._song_header.place_first(widget)

    def _show_state(self, state: PlaybackState) -> None:
        self._show_cover(state.cover)
        self._song_header.show_track(state.track)
        self._song_header.show_playing(state.is_playing)
        self._progress_border.set_visible(state.track is not None)
        self._progress_border.show_progress(
            state.elapsed_seconds, state.track.duration_seconds if state.track else 0)

    def _show_cover(self, cover: AlbumCover | None) -> None:
        palette = cover.palette if cover else DEFAULT_PALETTE
        self._gradient.show_palette(palette)
        self._progress_border.show_color(palette.light)
        if cover:
            self._cover_backdrop.show_cover(cover.image_data, cover.brightness)
        else:
            self._cover_backdrop.hide_cover()
