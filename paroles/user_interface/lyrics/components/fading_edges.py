from gi.repository import Adw, Gdk, Graphene, Gsk, Gtk

FADE_HEIGHT = 36


class FadingEdges(Adw.Bin):
    """Lets its child fade out at the top and bottom, whatever is behind it."""

    def do_snapshot(self, snapshot: Gtk.Snapshot) -> None:
        width, height = self.get_width(), self.get_height()
        fade_share = min(FADE_HEIGHT / max(height, 1), 0.5)
        area = Graphene.Rect().init(0, 0, width, height)
        snapshot.push_mask(Gsk.MaskMode.ALPHA)
        snapshot.append_linear_gradient(
            area, area.get_top_left(), area.get_bottom_left(),
            [_opacity_stop(0, 0), _opacity_stop(fade_share, 1),
             _opacity_stop(1 - fade_share, 1), _opacity_stop(1, 0)])
        snapshot.pop()
        Adw.Bin.do_snapshot(self, snapshot)
        snapshot.pop()


def _opacity_stop(offset: float, opacity: float) -> Gsk.ColorStop:
    color = Gdk.RGBA()
    color.alpha = opacity
    stop = Gsk.ColorStop()
    stop.offset, stop.color = offset, color
    return stop
