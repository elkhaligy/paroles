from paroles.application.ports import CoverLibrary, ImageColorSampler, ServiceUnavailable
from paroles.domain.album_cover import AlbumCover
from paroles.domain.color_palette import choose_palette
from paroles.domain.image_brightness import measure_brightness
from paroles.domain.track import Track


class CoverLoader:
    """Track in, its album cover with its colours out."""

    def __init__(self, library: CoverLibrary, color_sampler: ImageColorSampler):
        self._library = library
        self._color_sampler = color_sampler

    def load(self, track: Track) -> AlbumCover | None:
        """Return None without a usable cover. A missing cover is not worth an error message."""
        if not track.cover_url:
            return None
        try:
            image_data = self._library.load(track.cover_url)
            cover_colors = self._color_sampler.sample(image_data)
        except ServiceUnavailable:
            return None
        return AlbumCover(image_data, choose_palette(cover_colors),
                          measure_brightness(cover_colors))
