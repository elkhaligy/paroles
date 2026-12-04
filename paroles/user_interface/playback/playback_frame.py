from gi.repository import Adw, Gtk

from paroles.blocs.playback.playback_bloc import PlaybackBloc
from paroles.blocs.playback.playback_events import PlaybackToggled
from paroles.blocs.playback.playback_state import PlaybackState
from paroles.domain.color_palette import DEFAULT_PALETTE
from paroles.user_interface.playback.components.gradient_background import GradientBackground
from paroles.user_interface.playback.components.player_bar import PlayerBar


class PlaybackFrame(Adw.Bin):
    """Surrounds the app's content with the gradient background and the player bar."""

    def __init__(self, bloc: PlaybackBloc):
        super().__init__()
        self._background = GradientBackground()
        self._player_bar = PlayerBar(on_playback_toggled=lambda: bloc.add(PlaybackToggled()))
        self._foreground = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self._foreground.append(self._player_bar)
        layers = Gtk.Overlay(child=self._background)
        layers.add_overlay(self._foreground)
        layers.set_measure_overlay(self._foreground, True)
        self.set_child(layers)
        bloc.subscribe(self._show_state)

    def set_content(self, content: Gtk.Widget) -> None:
        """Called once, by the window."""
        self._foreground.prepend(content)

    def _show_state(self, state: PlaybackState) -> None:
        self._background.show_palette(state.cover.palette if state.cover else DEFAULT_PALETTE)
        self._player_bar.set_visible(state.track is not None)
        if state.track:
            self._player_bar.show_track(state.track)
            self._player_bar.show_cover(state.cover.image_data if state.cover else None)
            self._player_bar.show_playing(state.is_playing)
            self._player_bar.show_progress(state.elapsed_seconds, state.track.duration_seconds)
