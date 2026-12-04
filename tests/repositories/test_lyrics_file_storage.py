import tempfile
import unittest
from pathlib import Path

from paroles.domain.lyrics import LyricLine, Lyrics
from paroles.domain.track import Track
from paroles.repositories.lyrics_file_storage import LyricsFileStorage

TRACK = Track("/com/spotify/track/a", "Un", "Moi")
LYRICS = Lyrics((LyricLine("été", 1.5, "summer"), LyricLine("")), is_translated=True)


class LyricsFileStorageTests(unittest.TestCase):
    def setUp(self):
        temporary_folder = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_folder.cleanup)
        self.folder = Path(temporary_folder.name)
        self.storage = LyricsFileStorage(self.folder)

    def test_saved_lyrics_come_back_unchanged(self):
        self.assertIsNone(self.storage.load(TRACK))
        self.storage.save(TRACK, LYRICS)
        self.assertEqual(self.storage.load(TRACK), LYRICS)

    def test_damaged_and_older_files_are_ignored(self):
        self.storage.save(TRACK, LYRICS)
        [file] = self.folder.iterdir()
        for content in ("{broken", "[]", '{"lines": ["un"], "times": null, "english": ["one"]}'):
            with self.subTest(content=content):
                file.write_text(content)
                self.assertIsNone(self.storage.load(TRACK))
