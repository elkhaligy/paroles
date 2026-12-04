from collections.abc import Callable

from gi.repository import Gtk


class TranslationSwitch(Gtk.ToggleButton):
    """The eye button that keeps the English visible."""

    def __init__(self, on_switched: Callable[[bool], None]):
        super().__init__(icon_name="view-reveal-symbolic")
        self._on_switched = on_switched
        self._update_tooltip()
        self.connect("toggled", self._handle_toggled)

    def _handle_toggled(self, _button) -> None:
        self._update_tooltip()
        self._on_switched(self.get_active())

    def _update_tooltip(self) -> None:
        self.set_tooltip_text(
            "Show English only on hover" if self.get_active() else "Always show English")
