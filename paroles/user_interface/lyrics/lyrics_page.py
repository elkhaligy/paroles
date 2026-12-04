from gi.repository import Gtk

from paroles.blocs.lyrics.lyrics_bloc import LyricsBloc
from paroles.blocs.lyrics.lyrics_events import LineSelected, RetryRequested
from paroles.blocs.lyrics.lyrics_state import LyricsState, LyricsStatus
from paroles.user_interface.lyrics.components.fading_edges import FadingEdges
from paroles.user_interface.lyrics.components.lyrics_view import LyricsView
from paroles.user_interface.lyrics.components.message_page import MessagePage
from paroles.user_interface.lyrics.components.notice_banner import NoticeBanner

# Title and description for each status without lyrics.
MESSAGES = {
    LyricsStatus.PLAYER_CLOSED: ("Spotify is closed", "Open Spotify and play a song."),
    LyricsStatus.NOTHING_PLAYING: ("Nothing playing", "Play a song in Spotify to see its lyrics."),
    LyricsStatus.ADVERTISEMENT: ("Ad break", "Lyrics return with the next song."),
    LyricsStatus.SEARCHING: ("Finding lyrics…", ""),
    LyricsStatus.NOT_FOUND: ("No lyrics for this song", "The LRCLIB library doesn't have it yet."),
    LyricsStatus.LIBRARY_UNAVAILABLE: ("Couldn't reach the lyrics service",
                                       "Check your internet connection."),
}


class LyricsPage(Gtk.Box):
    """Gives each child its part of the lyrics state, and turns their callbacks into events."""

    def __init__(self, bloc: LyricsBloc):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self._notice_banner = NoticeBanner(on_retry=lambda: bloc.add(RetryRequested()))
        self._message_page = MessagePage(on_retry=lambda: bloc.add(RetryRequested()))
        self._lyrics_view = LyricsView(
            on_line_selected=lambda start_seconds: bloc.add(LineSelected(start_seconds)))

        self._lyrics_with_fading_edges = FadingEdges(child=self._lyrics_view)
        self._pages = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE, vexpand=True)
        self._pages.add_child(self._message_page)
        self._pages.add_child(self._lyrics_with_fading_edges)
        self.append(self._notice_banner)
        self.append(self._pages)
        bloc.subscribe(self._show_state)

    def set_translation_always_visible(self, is_always_visible: bool) -> None:
        self._lyrics_view.set_translation_always_visible(is_always_visible)

    def _show_state(self, state: LyricsState) -> None:
        self._show_notice(state)
        self._lyrics_view.show_lyrics(state.lyrics)
        self._lyrics_view.show_current_line(state.current_line_index)
        if state.status is LyricsStatus.READY:
            self._pages.set_visible_child(self._lyrics_with_fading_edges)
            return
        title, description = MESSAGES[state.status]
        self._message_page.show_message(
            title, description, can_retry=state.status is LyricsStatus.LIBRARY_UNAVAILABLE)
        self._pages.set_visible_child(self._message_page)

    def _show_notice(self, state: LyricsState) -> None:
        if state.has_translation_failed:
            self._notice_banner.show_notice("Couldn't translate this song", can_retry=True)
        elif state.lyrics and not state.lyrics.is_timed:
            self._notice_banner.show_notice(
                "No timing for this song, so it won't follow the music", can_retry=False)
        else:
            self._notice_banner.hide_notice()
