from dataclasses import dataclass

from gi.repository import Adw, Gdk, Graphene, Gsk, Gtk

from paroles.domain.color_palette import DEFAULT_PALETTE, Color, ColorPalette

COLOR_CHANGE_MS = 1200
# Distance from the middle of a glow and the share of its colour there. The curve has no visible
# edge, unlike a straight fade.
GLOW_FADE = ((0, 1), (0.2, 0.89), (0.4, 0.62), (0.6, 0.32), (0.8, 0.09), (1, 0))


@dataclass(frozen=True)
class Glow:
    """A soft spot of colour. Positions and sizes are shares of the window."""
    color: Color
    opacity: float
    middle_x: float
    middle_y: float
    width: float
    height: float


class GradientBackground(Gtk.Widget):
    """A smooth gradient that melts into the next palette.

    It stands still otherwise: moving it would redraw the whole window many times a second.
    """

    def __init__(self):
        super().__init__(can_target=False)
        self._palette = DEFAULT_PALETTE
        self._previous_palette = DEFAULT_PALETTE
        self._color_change = Adw.TimedAnimation.new(
            self, 0, 1, COLOR_CHANGE_MS,
            Adw.CallbackAnimationTarget.new(lambda _progress: self.queue_draw()))

    def show_palette(self, palette: ColorPalette) -> None:
        if palette == self._palette:
            return
        self._previous_palette, self._palette = self._palette, palette
        self._color_change.play()

    def do_snapshot(self, snapshot: Gtk.Snapshot) -> None:
        if self._color_change.get_state() is Adw.AnimationState.PLAYING:
            snapshot.push_cross_fade(self._color_change.get_value())
            self._draw(snapshot, self._previous_palette)
            snapshot.pop()
            self._draw(snapshot, self._palette)
            snapshot.pop()
        else:
            self._draw(snapshot, self._palette)

    def _draw(self, snapshot: Gtk.Snapshot, palette: ColorPalette) -> None:
        width, height = self.get_width(), self.get_height()
        area = Graphene.Rect().init(0, 0, width, height)
        snapshot.append_color(_rgba(palette.background, 1), area)
        for glow in _arrange_glows(palette):
            snapshot.append_radial_gradient(
                area, Graphene.Point().init(glow.middle_x * width, glow.middle_y * height),
                glow.width * width, glow.height * height, 0, 1,
                [_color_stop(distance, glow.color, glow.opacity * share)
                 for distance, share in GLOW_FADE])


def _arrange_glows(palette: ColorPalette) -> tuple[Glow, ...]:
    """Leave a dark area in the middle, behind the current line."""
    return (
        Glow(palette.deep, 0.85, middle_x=0.15, middle_y=0.0, width=1.1, height=0.6),
        Glow(palette.contrast, 0.80, middle_x=0.1, middle_y=1.0, width=1.0, height=0.55),
        Glow(palette.bright, 0.55, middle_x=1.05, middle_y=0.3, width=0.8, height=0.45),
        Glow(palette.accent, 0.50, middle_x=1.0, middle_y=0.85, width=0.75, height=0.4),
    )


def _rgba(color: Color, opacity: float) -> Gdk.RGBA:
    rgba = Gdk.RGBA()
    rgba.red, rgba.green, rgba.blue, rgba.alpha = color.red, color.green, color.blue, opacity
    return rgba


def _color_stop(offset: float, color: Color, opacity: float) -> Gsk.ColorStop:
    stop = Gsk.ColorStop()
    stop.offset, stop.color = offset, _rgba(color, opacity)
    return stop
