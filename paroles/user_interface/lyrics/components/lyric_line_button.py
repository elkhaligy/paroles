from collections.abc import Callable

from gi.repository import Gtk

from paroles.domain.lyrics import LyricLine

INSTRUMENTAL_SYMBOL = "♪"
# By the number of lines between this line and the current one.
DISTANCE_CSS_CLASSES = {0: "current", 1: "next-to-current", 2: "two-lines-away"}


class LyricLineButton(Gtk.Button):
    """One line of lyrics with its translation underneath. Timed lines can be clicked."""

    def __init__(self, line: LyricLine, on_selected: Callable[[float], None]):
        super().__init__(css_classes=["flat", "lyric-line"])
        self._distance_css_class: str | None = None
        is_timed = line.start_seconds is not None
        blank_text = INSTRUMENTAL_SYMBOL if is_timed else " "
        original_label = _create_label(line.text or blank_text, "original")
        self._translation_label = _create_label("", "translation")
        self.show_translation(line.translation)

        labels = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        labels.append(original_label)
        labels.append(self._translation_label)
        self.set_child(labels)

        if is_timed:
            self.set_cursor_from_name("pointer")
            self.update_property([Gtk.AccessibleProperty.DESCRIPTION], ["Play from this line"])
            self.connect("clicked", lambda _button: on_selected(line.start_seconds))
        else:
            self.add_css_class("untimed")
            self.set_can_focus(bool(line.text))

    def show_translation(self, translation: str) -> None:
        self._translation_label.set_label(translation)
        self._translation_label.set_visible(bool(translation))

    def show_distance(self, distance_from_current: int | None) -> None:
        """Lines further from the current one are fainter. None means no line is current."""
        css_class = DISTANCE_CSS_CLASSES.get(distance_from_current)
        if css_class == self._distance_css_class:
            return
        if self._distance_css_class:
            self.remove_css_class(self._distance_css_class)
        if css_class:
            self.add_css_class(css_class)
        self._distance_css_class = css_class


def _create_label(text: str, css_class: str) -> Gtk.Label:
    return Gtk.Label(label=text, xalign=0, wrap=True, css_classes=[css_class],
                     natural_wrap_mode=Gtk.NaturalWrapMode.WORD)
