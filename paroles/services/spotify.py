import time

from gi.repository import Gio, GLib

from paroles.core.models import Track

BUS_NAME = "org.mpris.MediaPlayer2.spotify"
BUS_PATH = "/org/mpris/MediaPlayer2"
PLAYER = "org.mpris.MediaPlayer2.Player"


class SpotifyPlayer:
    """Spotify over MPRIS. Position is polled, then interpolated between polls."""

    def __init__(self):
        self.on_change = lambda: None
        self.proxy = None
        self.track = None
        self.playing = False
        self._position = 0.0
        self._stamp = time.monotonic()
        self._polls = 0
        Gio.bus_watch_name(Gio.BusType.SESSION, BUS_NAME, Gio.BusNameWatcherFlags.NONE,
                           self._appeared, self._vanished)
        GLib.timeout_add_seconds(1, self._poll)

    def _appeared(self, connection, *_):
        Gio.DBusProxy.new(connection, Gio.DBusProxyFlags.NONE, None, BUS_NAME, BUS_PATH,
                          PLAYER, None, self._ready)

    def _ready(self, _source, result):
        try:
            self.proxy = Gio.DBusProxy.new_finish(result)
        except GLib.Error:
            return
        self.proxy.connect("g-properties-changed", lambda *_: self._read())
        self.proxy.connect("g-signal", self._signal)
        self._read()

    def _vanished(self, *_):
        self.proxy = self.track = None
        self.playing = False
        self.on_change()

    def _signal(self, _proxy, _sender, name, args):
        if name == "Seeked":
            self._set_position(args.unpack()[0] / 1e6)

    def _read(self):
        status = self.proxy.get_cached_property("PlaybackStatus")
        meta = self.proxy.get_cached_property("Metadata")
        meta = meta.unpack() if meta else {}
        position = self.position  # freeze the clock before the status changes
        self.playing = bool(status) and status.unpack() == "Playing"
        old = self.track.id if self.track else None
        track_id = meta.get("mpris:trackid")
        self.track = Track(
            id=track_id, title=meta.get("xesam:title", ""),
            artist=(meta.get("xesam:artist") or [""])[0], album=meta.get("xesam:album", ""),
            duration=meta.get("mpris:length", 0) / 1e6) if track_id else None
        self._set_position(position if track_id == old else 0)
        self._poll()
        self.on_change()

    def _poll(self):
        if self.proxy:
            self._polls += 1
            self.proxy.get_connection().call(
                BUS_NAME, BUS_PATH, "org.freedesktop.DBus.Properties", "Get",
                GLib.Variant("(ss)", (PLAYER, "Position")), GLib.VariantType("(v)"),
                Gio.DBusCallFlags.NONE, 1000, None, self._polled, self._polls)
        return GLib.SOURCE_CONTINUE

    def _polled(self, connection, result, number):
        try:
            value = connection.call_finish(result).unpack()[0]
        except GLib.Error:
            return
        if number == self._polls:  # ignore replies overtaken by a seek or track change
            self._set_position(value / 1e6)

    def _set_position(self, seconds):
        self._position, self._stamp = seconds, time.monotonic()

    @property
    def position(self):
        return self._position + (time.monotonic() - self._stamp if self.playing else 0)

    @property
    def running(self):
        return self.proxy is not None

    def _call(self, method, args=None):
        if self.proxy:
            self.proxy.call(method, args, Gio.DBusCallFlags.NONE, 2000, None, None)

    def play_pause(self):
        self._call("PlayPause")

    def play_from(self, seconds):
        if not self.track:
            return
        self._polls += 1
        self._set_position(seconds)
        self._call("SetPosition", GLib.Variant("(ox)", (self.track.id, int(seconds * 1e6))))
        if not self.playing:
            self._call("Play")
