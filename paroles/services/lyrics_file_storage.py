import json
import os
import re
import sys
from dataclasses import asdict
from pathlib import Path

from paroles.domain.lyrics import LyricLine, Lyrics
from paroles.domain.track import Track


def default_storage_folder() -> Path:
    cache_folder = os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache"
    return Path(cache_folder) / "paroles"


class LyricsFileStorage:
    """LyricsStorage that keeps one JSON file per track."""

    def __init__(self, folder: Path):
        self._folder = folder

    def load(self, track: Track) -> Lyrics | None:
        try:
            stored = json.loads(self._file_for(track).read_text(encoding="utf-8"))
            lines = tuple(LyricLine(**line) for line in stored["lines"])
            return Lyrics(lines, stored["is_translated"])
        except (OSError, ValueError, LookupError, TypeError):
            return None  # missing, damaged or from an older version: it is downloaded again

    def save(self, track: Track, lyrics: Lyrics) -> None:
        file = self._file_for(track)
        unfinished_file = file.with_suffix(".tmp")
        try:
            self._folder.mkdir(parents=True, exist_ok=True)
            unfinished_file.write_text(json.dumps(asdict(lyrics), ensure_ascii=False),
                                       encoding="utf-8")
            unfinished_file.replace(file)
        except OSError as error:
            print(f"Could not save lyrics: {error}", file=sys.stderr)

    def _file_for(self, track: Track) -> Path:
        safe_name = re.sub(r"\W+", "_", track.id).strip("_")
        return self._folder / f"{safe_name}.json"
