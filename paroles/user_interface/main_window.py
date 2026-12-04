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
        header_bar = Adw.HeaderBar(show_title=False)
        header_bar.pack_start(
            TranslationSwitch(on_switched=lyrics_page.set_translation_always_visible))
        layout = Adw.ToolbarView(content=lyrics_page, vexpand=True)
        layout.add_top_bar(header_bar)
        playback_frame.set_content(layout)
        self.set_content(playback_frame)
