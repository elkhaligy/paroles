"""How bright an image looks, so text on top of it can stay readable."""
from paroles.domain.color_palette import Color

SHARE_OF_DARKER_COLORS = 0.8  # bright areas decide, because text is hardest to read there


def measure_brightness(colors: list[Color]) -> float:
    """Return a value from 0 to 1. Expects colours sampled evenly from the image."""
    if not colors:
        return 0
    darkest_first = sorted(_brightness_of(color) for color in colors)
    return darkest_first[int((len(colors) - 1) * SHARE_OF_DARKER_COLORS)]


def _brightness_of(color: Color) -> float:
    """Green looks brighter to people than red, and red brighter than blue."""
    return 0.299 * color.red + 0.587 * color.green + 0.114 * color.blue
