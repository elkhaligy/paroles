from collections.abc import Callable

from gi.repository import Adw, GLib, Gtk

from paroles.domain.lyrics import Lyrics
from paroles.user_interface.lyrics.components.auto_scroller import AutoScroller
from paroles.user_interface.lyrics.components.lyric_line_button import LyricLineButton

LAYOUT_DELAY_MS = 50


class LyricsView(Gtk.ScrolledWindow):
    """Shows lyrics and highlights the current line."""

    def __init__(self, on_line_selected: Callable[[float], None]):
        super().__init__(hscrollbar_policy=Gtk.PolicyType.NEVER, vexpand=True,
                         vscrollbar_policy=Gtk.PolicyType.EXTERNAL)  # scrolls without a bar
        self._on_line_selected = on_line_selected
        self._lyrics: Lyrics | None = None
        self._line_buttons: list[LyricLineButton] = []
        self._current_line_index: int | None = None

        # The bottom margin leaves room to centre the last lines.
        self._line_column = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4,
                                    margin_start=12, margin_end=12, margin_top=36,
                                    margin_bottom=160)
        content = Adw.Clamp(child=self._line_column, maximum_size=720)
        self.set_child(content)
        self._auto_scroller = AutoScroller(self, content)
        self.set_translation_always_visible(False)

    def show_lyrics(self, lyrics: Lyrics | None) -> None:
        """Change only what differs from the lyrics on screen, so the reader keeps their place."""
        shown_lyrics, self._lyrics = self._lyrics, lyrics
        if lyrics == shown_lyrics:
            return
        if lyrics and shown_lyrics and lyrics.has_same_original_as(shown_lyrics):
            self._update_translations(lyrics)
        else:
            self._replace_lines(lyrics)

    def show_current_line(self, line_index: int | None) -> None:
        if line_index == self._current_line_index:
            return
        self._current_line_index = line_index
        for index, button in enumerate(self._line_buttons):
            button.show_distance(None if line_index is None else abs(index - line_index))
        self._auto_scroller.follow(
            None if line_index is None else self._line_buttons[line_index])

    def set_translation_always_visible(self, is_always_visible: bool) -> None:
        if is_always_visible:
            self.remove_css_class("translation-on-hover")
        else:
            self.add_css_class("translation-on-hover")

    def _replace_lines(self, lyrics: Lyrics | None) -> None:
        for button in self._line_buttons:
            self._line_column.remove(button)
        self._line_buttons = []
        self._current_line_index = None
        self._auto_scroller.reset()
        for line in lyrics.lines if lyrics else ():
            button = LyricLineButton(line, on_selected=self._handle_line_selected)
            self._line_buttons.append(button)
            self._line_column.append(button)
        GLib.timeout_add(LAYOUT_DELAY_MS, self._scroll_after_layout)

    def _update_translations(self, lyrics: Lyrics) -> None:
        for button, line in zip(self._line_buttons, lyrics.lines):
            button.show_translation(line.translation)
        GLib.timeout_add(LAYOUT_DELAY_MS, self._scroll_after_layout)

    def _handle_line_selected(self, start_seconds: float) -> None:
        self._auto_scroller.resume()
        self._on_line_selected(start_seconds)

    def _scroll_after_layout(self) -> bool:
        self._auto_scroller.scroll_to_followed()
        return GLib.SOURCE_REMOVE
