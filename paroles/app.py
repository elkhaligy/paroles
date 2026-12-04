"""Builds the app: the only place that picks concrete services."""
import sys
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, Gtk  # noqa: E402

from paroles import APP_ID, __version__  # noqa: E402
from paroles.core.loader import LyricsLoader  # noqa: E402
from paroles.services.cache import FileCache  # noqa: E402
from paroles.services.google import GoogleTranslator  # noqa: E402
from paroles.services.lrclib import LrclibSource  # noqa: E402
from paroles.services.spotify import SpotifyPlayer  # noqa: E402
from paroles.ui.window import Window  # noqa: E402


def on_main_thread(callback):
    GLib.idle_add(lambda: callback() and False)


class App(Adw.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID, version=__version__)

    def do_startup(self):
        Adw.Application.do_startup(self)
        css = Gtk.CssProvider()
        css.load_from_path(str(Path(__file__).parent / "ui" / "style.css"))
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    def do_activate(self):
        window = self.get_active_window()
        if not window:
            loader = LyricsLoader(LrclibSource(), GoogleTranslator(), FileCache(), on_main_thread)
            window = Window(self, SpotifyPlayer(), loader)
        window.present()


def main():
    return App().run(sys.argv)
