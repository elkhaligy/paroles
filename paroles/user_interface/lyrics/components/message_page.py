from collections.abc import Callable

from gi.repository import Adw, Gtk


class MessagePage(Adw.Bin):
    """A message that fills the page when there are no lyrics to show."""

    def __init__(self, on_retry: Callable[[], None]):
        super().__init__()
        self._retry_button = Gtk.Button(label="Try again", halign=Gtk.Align.CENTER,
                                        css_classes=["pill", "suggested-action"])
        self._retry_button.connect("clicked", lambda _button: on_retry())
        self._message = Adw.StatusPage(child=self._retry_button)
        self.set_child(self._message)

    def show_message(self, title: str, description: str, can_retry: bool) -> None:
        self._message.set_title(title)
        self._message.set_description(description)
        self._retry_button.set_visible(can_retry)
