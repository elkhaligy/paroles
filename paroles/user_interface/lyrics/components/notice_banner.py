from collections.abc import Callable

from gi.repository import Adw


class NoticeBanner(Adw.Bin):
    """A short notice above the lyrics."""

    def __init__(self, on_retry: Callable[[], None]):
        super().__init__()
        self._banner = Adw.Banner()
        self._banner.connect("button-clicked", lambda _banner: on_retry())
        self.set_child(self._banner)

    def show_notice(self, text: str, can_retry: bool) -> None:
        self._banner.set_title(text)
        self._banner.set_button_label("Try again" if can_retry else None)
        self._banner.set_revealed(True)

    def hide_notice(self) -> None:
        self._banner.set_revealed(False)
