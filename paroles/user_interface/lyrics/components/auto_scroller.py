import time

from gi.repository import Adw, Gtk

PAUSE_AFTER_USER_ACTION_SECONDS = 4
SCROLL_DURATION_MS = 450
TARGET_HEIGHT_FRACTION = 0.42  # slightly above the middle, to show more of what comes next


class AutoScroller:
    """Keeps one widget in view, and pauses while the user points or scrolls."""

    def __init__(self, scrolled_window: Gtk.ScrolledWindow, content: Gtk.Widget):
        self._scrolled_window = scrolled_window
        self._content = content
        self._adjustment = scrolled_window.get_vadjustment()
        self._followed_widget: Gtk.Widget | None = None
        self._paused_until = 0.0
        self._pointer_position: tuple[float, float] | None = None
        self._animation: Adw.TimedAnimation | None = None
        self._adjustment.connect("notify::page-size", lambda *_: self.scroll_to_followed())
        self._watch_user_actions()

    def follow(self, widget: Gtk.Widget | None) -> None:
        self._followed_widget = widget
        self.scroll_to_followed()

    def resume(self) -> None:
        self._paused_until = 0.0

    def reset(self) -> None:
        """Forget the followed widget and return to the top."""
        self._stop_animation()
        self._followed_widget = None
        self.resume()
        self._adjustment.set_value(0)

    def scroll_to_followed(self) -> None:
        if not self._followed_widget or time.monotonic() < self._paused_until:
            return
        has_position, bounds = self._followed_widget.compute_bounds(self._content)
        if not has_position or not bounds.get_height():
            return  # not laid out yet
        visible_height = self._adjustment.get_page_size()
        widget_middle = bounds.get_y() + bounds.get_height() / 2
        lowest_position = self._adjustment.get_upper() - visible_height
        target = widget_middle - visible_height * TARGET_HEIGHT_FRACTION
        self._animate_to(max(0, min(target, lowest_position)))

    def _animate_to(self, target: float) -> None:
        self._stop_animation()
        self._animation = Adw.TimedAnimation.new(
            self._scrolled_window, self._adjustment.get_value(), target, SCROLL_DURATION_MS,
            Adw.PropertyAnimationTarget.new(self._adjustment, "value"))
        self._animation.play()

    def _stop_animation(self) -> None:
        if self._animation:
            self._animation.pause()

    # ---------- user actions ----------

    def _watch_user_actions(self) -> None:
        pointer = Gtk.EventControllerMotion()
        pointer.connect("enter", self._handle_pointer)
        pointer.connect("motion", self._handle_pointer)
        # Pause on press, or the line slides away before the click completes.
        press = Gtk.GestureClick(propagation_phase=Gtk.PropagationPhase.CAPTURE)
        press.connect("pressed", lambda *_: self._pause())
        wheel = Gtk.EventControllerScroll(flags=Gtk.EventControllerScrollFlags.VERTICAL,
                                          propagation_phase=Gtk.PropagationPhase.CAPTURE)
        wheel.connect("scroll", self._handle_wheel)
        for controller in (pointer, press, wheel):
            self._scrolled_window.add_controller(controller)

    def _handle_pointer(self, _controller, x, y):
        # Content scrolling under a still pointer also counts as motion in GTK.
        if self._pointer_position != (x, y):
            self._pointer_position = (x, y)
            self._pause()

    def _handle_wheel(self, _controller, _dx, _dy):
        self._pause()
        return False  # let the view scroll as usual

    def _pause(self) -> None:
        self._paused_until = time.monotonic() + PAUSE_AFTER_USER_ACTION_SECONDS
        self._stop_animation()
