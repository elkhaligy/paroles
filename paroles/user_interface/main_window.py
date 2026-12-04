from gi.repository import Adw

from paroles.user_interface.lyrics.lyrics_page import LyricsPage
from paroles.user_interface.playback.playback_frame import PlaybackFrame
from paroles.user_interface.translation_switch import TranslationSwitch


class MainWindow(Adw.ApplicationWindow):
    """Arranges the components."""

    def __init__(self, application: Adw.Application, playback_frame: PlaybackFrame,
                 lyrics_page: LyricsPage):
        super().__init__(application=application, title="Paroles",
                         default_width=460, default_height=720)
        self.set_size_request(320, 360)
        playback_frame.place_first_in_header(
            TranslationSwitch(on_switched=lyrics_page.set_translation_always_visible))
        playback_frame.set_content(lyrics_page)
        self.set_content(playback_frame)
