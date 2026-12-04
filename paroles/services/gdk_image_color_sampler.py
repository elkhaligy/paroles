from gi.repository import Gdk, GLib

from paroles.application.ports import ServiceUnavailable
from paroles.domain.color_palette import Color

SAMPLES_PER_SIDE = 40
BYTES_PER_PIXEL = 4


class GdkImageColorSampler:
    """ImageColorSampler that reads an even grid of pixels."""

    def sample(self, image_data: bytes) -> list[Color]:
        try:
            texture = Gdk.Texture.new_from_bytes(GLib.Bytes.new(image_data))
        except GLib.Error as error:
            raise ServiceUnavailable("Not a readable image") from error
        downloader = Gdk.TextureDownloader.new(texture)
        downloader.set_format(Gdk.MemoryFormat.R8G8B8A8)
        pixel_bytes, bytes_per_row = downloader.download_bytes()
        pixels = pixel_bytes.get_data()

        colors = []
        for row in _sample_positions(texture.get_height()):
            for column in _sample_positions(texture.get_width()):
                start = row * bytes_per_row + column * BYTES_PER_PIXEL
                red, green, blue = pixels[start:start + 3]
                colors.append(Color(red / 255, green / 255, blue / 255))
        return colors


def _sample_positions(length: int) -> range:
    return range(0, length, max(1, length // SAMPLES_PER_SIDE))
