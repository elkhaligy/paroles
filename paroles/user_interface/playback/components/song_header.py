from collections.abc import Callable

from gi.repository import Adw, Gtk, Pango

from paroles.domain.track import Track


class SongHeader(Adw.Bin):
    """The title bar with the play button and the current song."""

    def __init__(self, on_playback_toggled: Callable[[], None]):
        super().__init__()
        self._playback_button = Gtk.Button()
        self._playback_button.connect("clicked", lambda _button: on_playback_toggled())
        self._title = _create_label("song-title")
        self._artist = _create_label("song-artist")
        self._song = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, valign=Gtk.Align.CENTER,
                             margin_start=6)
        self._song.append(self._title)
        self._song.append(self._artist)
        self._header_bar = Adw.HeaderBar(show_title=False)
        self._header_bar.pack_start(self._playback_button)
        self._header_bar.pack_start(self._song)
        self.set_child(self._header_bar)

    def place_first(self, widget: Gtk.Widget) -> None:
        """Put a widget before the play button."""
        for existing_widget in (self._playback_button, self._song):
            self._header_bar.remove(existing_widget)
        for widget_in_order in (widget, self._playback_button, self._song):
            self._header_bar.pack_start(widget_in_order)

    def show_track(self, track: Track | None) -> None:
        self._playback_button.set_visible(track is not None)
        self._song.set_visible(track is not None)
        if track:
            self._title.set_label(track.title)
            self._artist.set_label(track.artist)
            self._artist.set_visible(bool(track.artist))

    def show_playing(self, is_playing: bool) -> None:
        self._playback_button.set_tooltip_text("Pause" if is_playing else "Play")
        self._playback_button.set_icon_name(
            "media-playback-pause-symbolic" if is_playing else "media-playback-start-symbolic")


def _create_label(css_class: str) -> Gtk.Label:
    return Gtk.Label(xalign=0, ellipsize=Pango.EllipsizeMode.END, css_classes=[css_class])
