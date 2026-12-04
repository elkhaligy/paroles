import time
from bisect import bisect_right

from gi.repository import Adw, GLib, Gtk

HOLD_SCROLL = 4  # seconds to leave the view alone after the user touches it


class Line(Gtk.Button):
    def __init__(self, french, on_click):
        super().__init__(css_classes=["flat", "line"])
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        self.english = self._label("", "english")
        self.english.set_visible(False)
        box.append(self._label(french or "♪", "french"))
        box.append(self.english)
        self.set_child(box)
        if on_click:
            self.set_cursor_from_name("pointer")
            self.update_property([Gtk.AccessibleProperty.DESCRIPTION], ["Play from this line"])
            self.connect("clicked", lambda *_: on_click())

    @staticmethod
    def _label(text, css):
        return Gtk.Label(label=text, xalign=0, wrap=True, css_classes=[css],
                         natural_wrap_mode=Gtk.NaturalWrapMode.WORD)

    def set_english(self, text):
        self.english.set_label(text)
        self.english.set_visible(bool(text))


class LyricsView(Gtk.ScrolledWindow):
    """Lyrics that follow a position. Clicking a timed line calls on_seek(seconds)."""

    def __init__(self, on_seek):
        super().__init__(hscrollbar_policy=Gtk.PolicyType.NEVER, vexpand=True)
        self.on_seek = on_seek
        self.lines, self.times, self.active = [], None, -1
        self.hold_until = 0
        self.pointer = None
        self.scroll_animation = None

        self.column = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, margin_start=12,
                              margin_end=12, margin_top=24, margin_bottom=160)
        self.set_child(Adw.Clamp(child=self.column, maximum_size=720))
        self.set_english_always(False)
        self.get_vadjustment().connect("notify::page-size", lambda *_: self._recentre())

        motion = Gtk.EventControllerMotion()
        motion.connect("enter", self._moved)
        motion.connect("motion", self._moved)
        self.add_controller(motion)
        # Stop gliding on press, or the line slides away before the click completes.
        press = Gtk.GestureClick(propagation_phase=Gtk.PropagationPhase.CAPTURE)
        press.connect("pressed", lambda *_: self._hold())
        self.add_controller(press)
        wheel = Gtk.EventControllerScroll(flags=Gtk.EventControllerScrollFlags.VERTICAL,
                                          propagation_phase=Gtk.PropagationPhase.CAPTURE)
        wheel.connect("scroll", self._wheeled)
        self.add_controller(wheel)

    def show_lyrics(self, lyrics):
        self.clear()
        self.times = lyrics.times
        for i, text in enumerate(lyrics.lines):
            if lyrics.times:
                line = Line(text, lambda start=lyrics.times[i]: self._seek(start))
            else:
                line = Line(text or " ", None)
                line.add_css_class("unsynced")
                line.set_can_focus(bool(text))
            self.lines.append(line)
            self.column.append(line)
        if lyrics.english:
            self.show_english(lyrics.english)
        self.get_vadjustment().set_value(0)

    def show_english(self, english):
        for line, text in zip(self.lines, english):
            line.set_english(text)
        GLib.timeout_add(50, lambda: self._recentre() and False)  # after the new layout

    def clear(self):
        while child := self.column.get_first_child():
            self.column.remove(child)
        self.lines, self.times, self.active = [], None, -1
        self.hold_until = 0

    def set_english_always(self, always):
        if always:
            self.remove_css_class("hide-english")
        else:
            self.add_css_class("hide-english")

    def follow(self, position):
        """Highlight the line sung at `position` seconds."""
        if not self.times:
            return
        index = bisect_right(self.times, position + 0.05) - 1
        if index == self.active:
            return
        if self.active >= 0:
            self.lines[self.active].remove_css_class("active")
        self.active = index
        if index >= 0:
            self.lines[index].add_css_class("active")
        self._recentre()

    def _seek(self, seconds):
        self.hold_until = 0
        self.on_seek(seconds)

    # ---------- scrolling ----------

    def _moved(self, _controller, x, y):
        # Scrolling content under a still pointer also reports motion; ignore that.
        if self.pointer != (x, y):
            self._hold()
        self.pointer = (x, y)

    def _wheeled(self, *_):
        self._hold()
        return False

    def _hold(self):
        self.hold_until = time.monotonic() + HOLD_SCROLL
        if self.scroll_animation:
            self.scroll_animation.pause()

    def _recentre(self):
        if not 0 <= self.active < len(self.lines) or time.monotonic() < self.hold_until:
            return
        line = self.lines[self.active]
        ok, bounds = line.compute_bounds(self.column)
        if not ok or not bounds.get_height():
            return
        adjustment = self.get_vadjustment()
        page = adjustment.get_page_size()
        target = (bounds.get_y() + self.column.get_margin_top()
                  + bounds.get_height() / 2 - page * 0.42)
        target = max(0, min(target, adjustment.get_upper() - page))
        if self.scroll_animation:
            self.scroll_animation.pause()
        self.scroll_animation = Adw.TimedAnimation.new(
            self, adjustment.get_value(), target, 450,
            Adw.PropertyAnimationTarget.new(adjustment, "value"))
        self.scroll_animation.play()
