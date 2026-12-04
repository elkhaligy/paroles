import tempfile
import unittest
from unittest.mock import patch

from paroles.core.models import Lyrics, ServiceError, Track
from paroles.services import google, lrclib
from paroles.services.cache import FileCache
from paroles.services.google import GoogleTranslator


class GoogleTests(unittest.TestCase):
    def translate(self, lines, reply):
        with patch.object(google, "fetch_json", lambda url, params, form: reply(form["q"])):
            return GoogleTranslator().translate(lines)

    def test_merged_lines_stay_aligned(self):
        def merge(text):  # joins lines unless sent one at a time
            return [[[" / ".join("EN " + line for line in text.split("\n"))]], None, "fr"]
        self.assertEqual(self.translate(["un", "", "deux", "trois"], merge),
                         ["EN un", "", "EN deux", "EN trois"])

    def test_long_songs_are_split(self):
        sizes = []

        def echo(text):
            sizes.append(len(text))
            return [[[text.upper() + "!"]], None, "fr"] if "\n" not in text else [
                [["\n".join(line + " en" for line in text.split("\n"))]], None, "fr"]
        lines = [f"ligne {'x' * 90}"] * 40
        self.assertEqual(self.translate(lines, echo), [line + " en" for line in lines])
        self.assertGreater(len(sizes), 1)
        self.assertLessEqual(max(sizes), google.MAX_CHUNK)

    def test_english_song_is_left_alone(self):
        self.assertEqual(self.translate(["hello", "there"], lambda t: [[[t]], None, "en"]),
                         ["", ""])

    def test_odd_reply_is_a_service_error(self):
        with self.assertRaises(ServiceError):
            self.translate(["un"], lambda t: {})


class LrclibTests(unittest.TestCase):
    def test_search_fills_in_missing_timing(self):
        base = {"trackName": "Un", "artistName": "Moi", "duration": 100, "plainLyrics": "La"}

        def fetch(url, params, missing):
            return base if url.endswith("/get") else [base, base | {"syncedLyrics": "[00:01.00]La"}]
        with patch.object(lrclib, "fetch_json", fetch):
            found = lrclib.LrclibSource().find(Track("1", "Un", "Moi", duration=100))
        self.assertEqual(found.times, [1])


class CacheTests(unittest.TestCase):
    def test_round_trip_and_damage(self):
        with tempfile.TemporaryDirectory() as folder:
            cache, track = FileCache(folder), Track("/com/spotify/track/a", "t", "a")
            self.assertIsNone(cache.load(track))
            lyrics = Lyrics(["été"], [1.5], ["summer"])
            cache.save(track, lyrics)
            self.assertEqual(cache.load(track), lyrics)
            cache._path(track).write_text("{broken")
            self.assertIsNone(cache.load(track))
