import unittest

from paroles.application.cover_loader import CoverLoader
from paroles.application.ports import ServiceUnavailable
from paroles.domain.album_cover import AlbumCover
from paroles.domain.color_palette import Color, choose_palette
from paroles.domain.image_brightness import measure_brightness
from paroles.domain.track import Track

TRACK = Track("id", "Un", "Moi", cover_url="https://example.org/cover")
COVER_COLORS = [Color(1, 0, 0)]


class FakeCoverLibrary:
    def load(self, cover_url):
        return cover_url.encode()


class FakeColorSampler:
    def sample(self, image_data):
        return COVER_COLORS


class UnavailableService:
    def load(self, cover_url):
        raise ServiceUnavailable

    def sample(self, image_data):
        raise ServiceUnavailable


class CoverLoaderTests(unittest.TestCase):
    def test_cover_comes_with_its_colours(self):
        cover = CoverLoader(FakeCoverLibrary(), FakeColorSampler()).load(TRACK)
        self.assertEqual(cover, AlbumCover(b"https://example.org/cover",
                                           choose_palette(COVER_COLORS),
                                           measure_brightness(COVER_COLORS)))

    def test_track_without_cover(self):
        loader = CoverLoader(UnavailableService(), UnavailableService())
        self.assertIsNone(loader.load(Track("id", "Un", "Moi")))

    def test_failed_download_and_unreadable_image_give_no_cover(self):
        self.assertIsNone(CoverLoader(UnavailableService(), FakeColorSampler()).load(TRACK))
        self.assertIsNone(CoverLoader(FakeCoverLibrary(), UnavailableService()).load(TRACK))
