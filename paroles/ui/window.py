from gi.repository import Adw, GLib, Gtk

from paroles.core.loader import Status
from paroles.ui.lyrics_view import LyricsView


class Window(Adw.ApplicationWindow):
    """Shows what the player is playing and what the loader found for it."""

    def __init__(self, app, player, loader):
        super().__init__(application=app, title="Paroles", default_width=460, default_height=680)
        self.set_size_request(320, 300)
        self.player, self.loader = player, loader
        self.shown_id = None

        self.heading = Adw.WindowTitle(title="Paroles")
        self.play_button = Gtk.Button()
        self.play_button.connect("clicked", lambda *_: player.play_pause())
        self.english_button = Gtk.ToggleButton(icon_name="view-reveal-symbolic",
                                               tooltip_text="Always show English")
        self.english_button.connect("toggled", self._toggle_english)
        header = Adw.HeaderBar(title_widget=self.heading)
        header.pack_start(self.play_button)
        header.pack_end(self.english_button)

        self.banner = Adw.Banner()
        self.banner.connect("button-clicked", self._retry)
        self.lyrics = LyricsView(on_seek=player.play_from)
        self.status = Adw.StatusPage()
        self.retry_button = Gtk.Button(label="Try again", halign=Gtk.Align.CENTER,
                                       css_classes=["pill", "suggested-action"])
        self.retry_button.connect("clicked", self._retry)
        self.status.set_child(self.retry_button)

        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE)
        self.stack.add_named(self.status, "status")
        self.stack.add_named(self.lyrics, "lyrics")
        view = Adw.ToolbarView(content=self.stack)
        view.add_top_bar(header)
        view.add_top_bar(self.banner)
        self.set_content(view)

        player.on_change = self._player_changed
        loader.on_status = self._loader_changed
        self._player_changed()
        GLib.timeout_add(100, self._tick)

    def _tick(self):
        self.lyrics.follow(self.player.position)
        return GLib.SOURCE_CONTINUE

    def _player_changed(self):
        player, track = self.player, self.player.track
        self.play_button.set_sensitive(player.running)
        self.play_button.set_icon_name("media-playback-pause-symbolic" if player.playing
                                       else "media-playback-start-symbolic")
        self.play_button.set_tooltip_text("Pause" if player.playing else "Play")
        self.heading.set_title(track.title if track else "Paroles")
        self.heading.set_subtitle(track.artist if track else "")

        if track and track.id == self.shown_id:
            return
        self.shown_id = track.id if track else None
        if track and not track.is_ad:
            self.loader.load(track)
            return
        self.loader.cancel()
        if track:
            self._message("Ad break", "Lyrics return with the next song.")
        elif player.running:
            self._message("Nothing playing", "Play a song in Spotify to see its lyrics.")
        else:
            self._message("Spotify is closed", "Open Spotify and play a song.")

    def _loader_changed(self, status, lyrics):
        match status:
            case Status.SEARCHING:
                self._message("Finding lyrics…")
            case Status.NOT_FOUND:
                self._message("No lyrics for this song", "The LRCLIB library doesn't have it yet.")
            case Status.OFFLINE:
                self._message("Couldn't reach the lyrics service",
                              "Check your internet connection.", retry=True)
            case Status.FOUND:
                self.lyrics.show_lyrics(lyrics)
                if not lyrics.times:
                    self._show_banner("No timing for this song, so it won't follow the music")
                self.stack.set_visible_child_name("lyrics")
            case Status.TRANSLATED:
                self.lyrics.show_english(lyrics.english)
            case Status.TRANSLATION_FAILED:
                self._show_banner("Couldn't translate this song", "Try again")

    def _message(self, title, text="", retry=False):
        self.banner.set_revealed(False)
        self.lyrics.clear()
        self.status.set_title(title)
        self.status.set_description(text)
        self.retry_button.set_visible(retry)
        self.stack.set_visible_child_name("status")

    def _show_banner(self, title, button=None):
        self.banner.set_title(title)
        self.banner.set_button_label(button)
        self.banner.set_revealed(True)

    def _retry(self, *_):
        if self.player.track:
            self.loader.load(self.player.track)

    def _toggle_english(self, button):
        always = button.get_active()
        self.lyrics.set_english_always(always)
        button.set_tooltip_text("Show English only on hover" if always else "Always show English")
