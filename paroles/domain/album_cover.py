from dataclasses import dataclass

from paroles.domain.color_palette import ColorPalette


@dataclass(frozen=True)
class AlbumCover:
    image_data: bytes  # an encoded image, such as a JPEG file
    palette: ColorPalette
    brightness: float  # from 0 to 1
