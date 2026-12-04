from collections.abc import Callable

from gi.repository import Gio, GLib

from paroles.domain.track import Track
from paroles.repositories.playback_clock import PlaybackClock

# MPRIS is the standard way for Linux apps to see and control a media player.
BUS_NAME = "org.mpris.MediaPlayer2.spotify"
OBJECT_PATH = "/org/mpris/MediaPlayer2"
PLAYER_INTERFACE = "org.mpris.MediaPlayer2.Player"
PROPERTIES_INTERFACE = "org.freedesktop.DBus.Properties"
MICROSECONDS = 1_000_000
REPLY_TIMEOUT_MS = 2000


def track_from_metadata(metadata: dict) -> Track | None:
    track_id = metadata.get("mpris:trackid")
    if not track_id:
        return None
    artists = metadata.get("xesam:artist") or [""]
    return Track(
        id=track_id,
        title=metadata.get("xesam:title", ""),
        artist=artists[0],
        album=metadata.get("xesam:album", ""),
        duration_seconds=metadata.get("mpris:length", 0) / MICROSECONDS,
        is_advertisement="/ad/" in track_id,
        cover_url=metadata.get("mpris:artUrl", ""))


def _track_id(track: Track | None) -> str | None:
    return track.id if track else None


class SpotifyPlayer:
    """MusicPlayer backed by the Spotify desktop app."""

    def __init__(self):
        self.current_track: Track | None = None
        self.is_playing = False
        self._spotify: Gio.DBusProxy | None = None
        self._clock = PlaybackClock()
        self._listeners: list[Callable[[], None]] = []
        self._latest_position_request = 0
        Gio.bus_watch_name(Gio.BusType.SESSION, BUS_NAME, Gio.BusNameWatcherFlags.NONE,
                           self._handle_spotify_opened, self._handle_spotify_closed)
        GLib.timeout_add_seconds(1, self._request_position_every_second)

    @property
    def is_running(self) -> bool:
        return self._spotify is not None

    @property
    def position_seconds(self) -> float:
        return self._clock.position_seconds

    def subscribe(self, on_playback_changed: Callable[[], None]) -> None:
        self._listeners.append(on_playback_changed)

    def toggle_playback(self) -> None:
        self._send_command("PlayPause")

    def play_from(self, position_seconds: float) -> None:
        if not self.current_track:
            return
        self._ignore_pending_positions()
        self._clock.set_position(position_seconds)
        self._send_command("SetPosition", GLib.Variant(
            "(ox)", (self.current_track.id, int(position_seconds * MICROSECONDS))))
        if not self.is_playing:
            self._send_command("Play")

    # ---------- connection ----------

    def _handle_spotify_opened(self, connection, _bus_name, _owner):
        Gio.DBusProxy.new(connection, Gio.DBusProxyFlags.NONE, None, BUS_NAME, OBJECT_PATH,
                          PLAYER_INTERFACE, None, self._handle_connected)

    def _handle_connected(self, _source, result):
        try:
            self._spotify = Gio.DBusProxy.new_finish(result)
        except GLib.Error:
            return  # Spotify closed again before the connection was ready
        self._spotify.connect("g-properties-changed", lambda *_: self._read_playback())
        self._spotify.connect("g-signal", self._handle_signal)
        self._read_playback()

    def _handle_spotify_closed(self, _connection, _bus_name):
        self._spotify = None
        self.current_track = None
        self.is_playing = False
        self._clock.set_running(False)
        self._notify_listeners()

    def _send_command(self, method, parameters=None):
        if self._spotify:
            self._spotify.call(method, parameters, Gio.DBusCallFlags.NONE, REPLY_TIMEOUT_MS,
                               None, None)

    def _notify_listeners(self):
        for on_playback_changed in self._listeners:
            on_playback_changed()

    # ---------- what is playing ----------

    def _read_playback(self):
        previous_track = self.current_track
        self.current_track = track_from_metadata(self._read_property("Metadata") or {})
        self.is_playing = self._read_property("PlaybackStatus") == "Playing"
        self._clock.set_running(self.is_playing)
        if _track_id(self.current_track) != _track_id(previous_track):
            self._clock.set_position(0)
        self._request_position()
        self._notify_listeners()

    def _read_property(self, name):
        value = self._spotify.get_cached_property(name)
        return value.unpack() if value else None

    def _handle_signal(self, _proxy, _sender, signal_name, parameters):
        if signal_name == "Seeked":
            self._ignore_pending_positions()
            self._clock.set_position(parameters.unpack()[0] / MICROSECONDS)

    # ---------- position ----------
    # Spotify does not announce its position while playing, so it has to be asked.

    def _request_position_every_second(self):
        self._request_position()
        return GLib.SOURCE_CONTINUE

    def _request_position(self):
        if not self._spotify:
            return
        self._latest_position_request += 1
        self._spotify.get_connection().call(
            BUS_NAME, OBJECT_PATH, PROPERTIES_INTERFACE, "Get",
            GLib.Variant("(ss)", (PLAYER_INTERFACE, "Position")), GLib.VariantType("(v)"),
            Gio.DBusCallFlags.NONE, REPLY_TIMEOUT_MS, None,
            self._handle_position, self._latest_position_request)

    def _handle_position(self, connection, result, request):
        try:
            position_microseconds = connection.call_finish(result).unpack()[0]
        except GLib.Error:
            return  # the next request will correct the clock
        if request == self._latest_position_request:
            self._clock.set_position(position_microseconds / MICROSECONDS)

    def _ignore_pending_positions(self):
        """Answers already on their way describe the position before a jump."""
        self._latest_position_request += 1
