"""Choose a palette that keeps a cover's hues but always suits light text on top."""
import colorsys
from dataclasses import dataclass

HUE_GROUPS = 24
MIN_HUE_DISTANCE = 0.1  # of the colour circle, so the chosen hues look different
MIN_COLORFULNESS = 0.04  # below this average, a cover counts as black and white
NEIGHBOUR_HUE_SHIFT = 0.08


@dataclass(frozen=True)
class Color:
    """Each part is between 0 and 1."""
    red: float
    green: float
    blue: float


@dataclass(frozen=True)
class ColorPalette:
    background: Color  # nearly black
    deep: Color
    bright: Color
    contrast: Color
    accent: Color
    light: Color  # stands out on all the others


def palette_from_hues(main_hue: float, second_hue: float, third_hue: float,
                      saturation: float = 1) -> ColorPalette:
    """Lightness is fixed for each role, so no cover can make the text unreadable."""
    def color(hue, lightness, role_saturation):
        return Color(*colorsys.hls_to_rgb(hue % 1, lightness, role_saturation * saturation))
    return ColorPalette(
        background=color(main_hue, 0.13, 0.16),
        deep=color(main_hue, 0.40, 0.58),
        bright=color(main_hue, 0.66, 0.75),
        contrast=color(second_hue, 0.34, 0.50),
        accent=color(third_hue, 0.64, 0.85),
        light=color(third_hue, 0.83, 0.90))


# Indigo, green and orange.
DEFAULT_PALETTE = palette_from_hues(0.65, 0.27, 0.08)


def choose_palette(cover_colors: list[Color]) -> ColorPalette:
    """Use the cover's strongest hues. Expects colours sampled evenly from the cover."""
    if not cover_colors:
        return DEFAULT_PALETTE
    hue_strengths = [0.0] * HUE_GROUPS
    for cover_color in cover_colors:
        hue, _, _ = colorsys.rgb_to_hsv(cover_color.red, cover_color.green, cover_color.blue)
        hue_strengths[int(hue * HUE_GROUPS) % HUE_GROUPS] += _colorfulness(cover_color)
    if sum(hue_strengths) / len(cover_colors) < MIN_COLORFULNESS:
        return palette_from_hues(0.6, 0.6, 0.6, saturation=0.15)
    return palette_from_hues(*_strongest_hues(hue_strengths))


def _colorfulness(color: Color) -> float:
    parts = (color.red, color.green, color.blue)
    return max(parts) - min(parts)


def _strongest_hues(hue_strengths: list[float]) -> list[float]:
    """Return three hues, adding neighbours of the main one if the cover has fewer."""
    strongest_first = sorted(range(HUE_GROUPS), key=hue_strengths.__getitem__, reverse=True)
    min_strength = hue_strengths[strongest_first[0]] * 0.08
    hues = []
    for group in strongest_first:
        hue = (group + 0.5) / HUE_GROUPS
        is_different = all(_hue_distance(hue, other) >= MIN_HUE_DISTANCE for other in hues)
        if hue_strengths[group] > min_strength and is_different:
            hues.append(hue)
    neighbours = [hues[0] + NEIGHBOUR_HUE_SHIFT, hues[0] - NEIGHBOUR_HUE_SHIFT]
    return (hues + neighbours)[:3]


def _hue_distance(first_hue: float, second_hue: float) -> float:
    distance = abs(first_hue - second_hue) % 1
    return min(distance, 1 - distance)
