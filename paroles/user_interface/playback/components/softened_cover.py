"""Prepares an album cover to stand behind the lyrics."""
from gi.repository import Gdk, GLib, Graphene, Gsk, Gtk

SIDE = 640  # pixels, as large as Spotify's covers
SOFT_EDGE = 0.2  # share of the side that fades to transparent
BRIGHTEST_BEHIND_TEXT = 0.42
LEAST_DIMMING = 0.25


def create_softened_cover(image_data: bytes, brightness: float) -> Gdk.Texture:
    """Return a square with soft edges, dark enough for white text.

    The result is a finished picture, because softening it again for every frame is slow.
    """
    cover = Gdk.Texture.new_from_bytes(GLib.Bytes.new(image_data))
    square = Graphene.Rect().init(0, 0, SIDE, SIDE)
    snapshot = Gtk.Snapshot()
    _push_soft_edges(snapshot, square, square.get_top_left(), square.get_top_right())
    _push_soft_edges(snapshot, square, square.get_top_left(), square.get_bottom_left())
    snapshot.append_scaled_texture(cover, Gsk.ScalingFilter.TRILINEAR, square)
    snapshot.append_color(Gdk.RGBA(0, 0, 0, _dimming_for(brightness)), square)
    snapshot.pop()
    snapshot.pop()
    return _render(snapshot.to_node(), square)


def _dimming_for(brightness: float) -> float:
    """Return 0 to keep the picture as it is, up to 1 for black."""
    needed_dimming = 1 - BRIGHTEST_BEHIND_TEXT / max(brightness, BRIGHTEST_BEHIND_TEXT)
    return max(needed_dimming, LEAST_DIMMING)


def _push_soft_edges(snapshot: Gtk.Snapshot, area: Graphene.Rect, start: Graphene.Point,
                     end: Graphene.Point) -> None:
    """Fade whatever is drawn until the next pop at both ends of the line from start to end."""
    snapshot.push_mask(Gsk.MaskMode.ALPHA)
    snapshot.append_linear_gradient(area, start, end, [
        _opacity_stop(0, 0), _opacity_stop(SOFT_EDGE / 2, 0.5), _opacity_stop(SOFT_EDGE, 1),
        _opacity_stop(1 - SOFT_EDGE, 1), _opacity_stop(1 - SOFT_EDGE / 2, 0.5),
        _opacity_stop(1, 0)])
    snapshot.pop()


def _opacity_stop(offset: float, opacity: float) -> Gsk.ColorStop:
    stop = Gsk.ColorStop()
    stop.offset, stop.color = offset, Gdk.RGBA(0, 0, 0, opacity)
    return stop


def _render(node: Gsk.RenderNode, area: Graphene.Rect) -> Gdk.Texture:
    renderer = Gsk.CairoRenderer()
    renderer.realize_for_display(Gdk.Display.get_default())
    try:
        return renderer.render_texture(node, area)
    finally:
        renderer.unrealize()
