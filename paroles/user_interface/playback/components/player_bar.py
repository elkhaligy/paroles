from collections.abc import Callable

from gi.repository import Gdk, GLib, Gtk, Pango

from paroles.domain.track import Track

COVER_SIZE = 48
MISSING_COVER_ICON = "audio-x-generic-symbolic"


class PlayerBar(Gtk.Box):
    """The current song with its cover, play button and progress."""

    def __init__(self, on_playback_toggled: Callable[[], None]):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=10,
                         css_classes=["player-bar"])
        self._cover_data: bytes | None = None
        self._cover = Gtk.Image(icon_name=MISSING_COVER_ICON, pixel_size=COVER_SIZE,
                                overflow=Gtk.Overflow.HIDDEN, css_classes=["cover"],
                                accessible_role=Gtk.AccessibleRole.PRESENTATION)
        self._title = _create_label("song-title")
        self._artist = _create_label("song-artist")
        self._playback_button = Gtk.Button(valign=Gtk.Align.CENTER,
                                           css_classes=["circular", "playback-button"])
        self._playback_button.connect("clicked", lambda _button: on_playback_toggled())
        self._progress = Gtk.ProgressBar()

        song = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, valign=Gtk.Align.CENTER,
                       spacing=2, hexpand=True)
        song.append(self._title)
        song.append(self._artist)
        top_row = Gtk.Box(spacing=12)
        for widget in (self._cover, song, self._playback_button):
            top_row.append(widget)
        self.append(top_row)
        self.append(self._progress)

    def show_track(self, track: Track) -> None:
        self._title.set_label(track.title)
        self._artist.set_label(track.artist)
        self._artist.set_visible(bool(track.artist))

    def show_cover(self, image_data: bytes | None) -> None:
        if image_data == self._cover_data:
            return
        self._cover_data = image_data
        if image_data:
            self._cover.set_from_paintable(Gdk.Texture.new_from_bytes(GLib.Bytes.new(image_data)))
        else:
            self._cover.set_from_icon_name(MISSING_COVER_ICON)

    def show_playing(self, is_playing: bool) -> None:
        self._playback_button.set_tooltip_text("Pause" if is_playing else "Play")
        self._playback_button.set_icon_name(
            "media-playback-pause-symbolic" if is_playing else "media-playback-start-symbolic")

    def show_progress(self, elapsed_seconds: int, duration_seconds: float) -> None:
        self._progress.set_visible(duration_seconds > 0)
        if duration_seconds > 0:
            self._progress.set_fraction(min(elapsed_seconds / duration_seconds, 1))


def _create_label(css_class: str) -> Gtk.Label:
    return Gtk.Label(xalign=0, ellipsize=Pango.EllipsizeMode.END, css_classes=[css_class])
