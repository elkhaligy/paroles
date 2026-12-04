import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from paroles.services.ports import ServiceUnavailable
from paroles.repositories.spotify_cover_library import SpotifyCoverLibrary

COVER_URL = "https://example.org/cover"
REQUEST = "paroles.repositories.spotify_cover_library.request_bytes"


class SpotifyCoverLibraryTests(unittest.TestCase):
    def setUp(self):
        temporary_folder = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_folder.cleanup)
        self.library = SpotifyCoverLibrary(Path(temporary_folder.name) / "covers")

    def test_cover_is_downloaded_only_once(self):
        with patch(REQUEST, return_value=b"image") as request:
            self.assertEqual(self.library.load(COVER_URL), b"image")
            self.assertEqual(self.library.load(COVER_URL), b"image")
        request.assert_called_once_with(COVER_URL)

    def test_only_web_addresses_are_opened(self):
        with patch(REQUEST) as request, self.assertRaises(ServiceUnavailable):
            self.library.load("file:///etc/passwd")
        request.assert_not_called()
