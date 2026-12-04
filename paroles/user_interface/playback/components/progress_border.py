from gi.repository import Gdk, Gsk, Gtk

from paroles.domain.color_palette import Color

LINE_WIDTH = 2
WINDOW_CORNER_RADIUS = 15  # libadwaita's own
SQUARE_WINDOW_CSS_CLASSES = ("maximized", "fullscreen", "tiled")
TRACK_OPACITY = 0.12


class ProgressBorder(Gtk.Widget):
    """A thin line that grows clockwise around the window, from the top centre."""

    def __init__(self):
        super().__init__(can_target=False, accessible_role=Gtk.AccessibleRole.PROGRESS_BAR)
        self._fraction = 0.0
        self._color = Color(1, 1, 1)

    def show_progress(self, elapsed_seconds: int, duration_seconds: float) -> None:
        fraction = min(elapsed_seconds / duration_seconds, 1) if duration_seconds > 0 else 0
        if fraction != self._fraction:
            self._fraction = fraction
            self.update_property([Gtk.AccessibleProperty.VALUE_NOW], [fraction])
            self.queue_draw()

    def show_color(self, color: Color) -> None:
        if color != self._color:
            self._color = color
            self.queue_draw()

    def do_snapshot(self, snapshot: Gtk.Snapshot) -> None:
        border = _create_border(self.get_width(), self.get_height(), self._corner_radius())
        snapshot.append_stroke(border, Gsk.Stroke.new(LINE_WIDTH),
                               _rgba(Color(1, 1, 1), TRACK_OPACITY))
        if self._fraction > 0:
            snapshot.append_stroke(border, _create_progress_stroke(border, self._fraction),
                                   _rgba(self._color, 1))

    def _corner_radius(self) -> int:
        is_square = any(map(self.get_root().has_css_class, SQUARE_WINDOW_CSS_CLASSES))
        return 0 if is_square else WINDOW_CORNER_RADIUS


def _create_border(width: float, height: float, corner_radius: float) -> Gsk.Path:
    near = LINE_WIDTH / 2  # keeps the whole line inside the window
    right, bottom = width - near, height - near
    radius = max(corner_radius - near, 0)
    border = Gsk.PathBuilder()

    def turn_corner(x, y):
        border.svg_arc_to(radius, radius, 0, False, True, x, y)

    border.move_to(width / 2, near)
    border.line_to(right - radius, near)
    turn_corner(right, near + radius)
    border.line_to(right, bottom - radius)
    turn_corner(right - radius, bottom)
    border.line_to(near + radius, bottom)
    turn_corner(near, bottom - radius)
    border.line_to(near, near + radius)
    turn_corner(near + radius, near)
    border.close()
    return border.to_path()


def _create_progress_stroke(border: Gsk.Path, fraction: float) -> Gsk.Stroke:
    """Return a stroke with one dash, which covers the finished part of the border."""
    length = Gsk.PathMeasure.new(border).get_length()
    stroke = Gsk.Stroke.new(LINE_WIDTH)
    stroke.set_dash([length * fraction, length])
    return stroke


def _rgba(color: Color, opacity: float) -> Gdk.RGBA:
    return Gdk.RGBA(color.red, color.green, color.blue, opacity)
