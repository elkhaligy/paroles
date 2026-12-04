"""Starts the app. The only file that chooses which repository fulfils each interface."""
import sys
import threading
import time
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, Gtk  # noqa: E402

from paroles import APP_ID, __version__  # noqa: E402
from paroles.services.background_cover_loader import BackgroundCoverLoader  # noqa: E402
from paroles.services.background_lyrics_loader import BackgroundLyricsLoader  # noqa: E402
from paroles.services.cover_loader import CoverLoader  # noqa: E402
from paroles.services.latest_background_task import LatestBackgroundTask  # noqa: E402
from paroles.services.lyrics_finder import LyricsFinder  # noqa: E402
from paroles.services.lyrics_loader import LyricsLoader  # noqa: E402
from paroles.services.lyrics_translator import LyricsTranslator  # noqa: E402
from paroles.services.playback_service import PlaybackService  # noqa: E402
from paroles.blocs.lyrics.lyrics_bloc import LyricsBloc  # noqa: E402
from paroles.blocs.lyrics import lyrics_events  # noqa: E402
from paroles.blocs.playback import playback_events  # noqa: E402
from paroles.blocs.playback.playback_bloc import PlaybackBloc  # noqa: E402
from paroles.repositories.gdk_image_color_sampler import GdkImageColorSampler  # noqa: E402
from paroles.repositories.google_text_translator import GoogleTextTranslator  # noqa: E402
from paroles.repositories.lrclib_library import LrclibLibrary  # noqa: E402
from paroles.repositories.lyrics_file_storage import (LyricsFileStorage,  # noqa: E402
                                                  default_storage_folder)
from paroles.repositories.spotify_cover_library import SpotifyCoverLibrary  # noqa: E402
from paroles.repositories.spotify_player import SpotifyPlayer  # noqa: E402
from paroles.user_interface.lyrics.lyrics_page import LyricsPage  # noqa: E402
from paroles.user_interface.main_window import MainWindow  # noqa: E402
from paroles.user_interface.playback.playback_frame import PlaybackFrame  # noqa: E402

TARGET_LANGUAGE = "en"
WAIT_BEFORE_SEARCHING_SECONDS = 0.4
POSITION_INTERVAL_MS = 100
STYLE_FILE = Path(__file__).parent / "user_interface" / "style.css"


class ParolesApplication(Adw.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID, version=__version__)

    def do_startup(self):
        Adw.Application.do_startup(self)
        self.get_style_manager().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        style = Gtk.CssProvider()
        style.load_from_path(str(STYLE_FILE))
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), style, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    def do_activate(self):
        window = self.get_active_window() or create_main_window(self)
        window.present()


def create_main_window(application: Adw.Application) -> MainWindow:
    playback = PlaybackService(SpotifyPlayer())
    playback_bloc = PlaybackBloc(playback, create_cover_loader())
    lyrics_bloc = LyricsBloc(playback, create_lyrics_loader())
    report_position_regularly(playback, playback_bloc, lyrics_bloc)
    return MainWindow(application, PlaybackFrame(playback_bloc), LyricsPage(lyrics_bloc))


def create_lyrics_loader() -> BackgroundLyricsLoader:
    loader = LyricsLoader(
        storage=LyricsFileStorage(default_storage_folder()),
        finder=LyricsFinder(LrclibLibrary()),
        translator=LyricsTranslator(GoogleTextTranslator(), TARGET_LANGUAGE))
    return BackgroundLyricsLoader(
        loader,
        LatestBackgroundTask(run_in_background, run_on_main_thread),
        wait_before_searching=lambda: time.sleep(WAIT_BEFORE_SEARCHING_SECONDS))


def create_cover_loader() -> BackgroundCoverLoader:
    loader = CoverLoader(SpotifyCoverLibrary(default_storage_folder() / "covers"),
                         GdkImageColorSampler())
    return BackgroundCoverLoader(
        loader, LatestBackgroundTask(run_in_background, run_on_main_thread))


def report_position_regularly(playback: PlaybackService, playback_bloc: PlaybackBloc,
                              lyrics_bloc: LyricsBloc) -> None:
    def report_position():
        position_seconds = playback.position_seconds
        playback_bloc.add(playback_events.PositionChanged(position_seconds))
        lyrics_bloc.add(lyrics_events.PositionChanged(position_seconds))
        return GLib.SOURCE_CONTINUE
    GLib.timeout_add(POSITION_INTERVAL_MS, report_position)


def run_in_background(task):
    threading.Thread(target=task, daemon=True).start()


def run_on_main_thread(task):
    def run_once():
        task()
        return GLib.SOURCE_REMOVE
    GLib.idle_add(run_once)


def main() -> int:
    return ParolesApplication().run(sys.argv)
