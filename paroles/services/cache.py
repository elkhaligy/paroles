import json
import os
import re
import sys
from dataclasses import asdict
from pathlib import Path

from paroles.core.models import Lyrics


def default_dir():
    return Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "paroles"


class FileCache:
    """One JSON file per track. Failures only cost a new download."""

    def __init__(self, folder=None):
        self.folder = Path(folder or default_dir())

    def _path(self, track):
        return self.folder / (re.sub(r"\W+", "_", track.id).strip("_") + ".json")

    def load(self, track):
        try:
            return Lyrics(**json.loads(self._path(track).read_text()))
        except (OSError, ValueError, TypeError):
            return None

    def save(self, track, lyrics):
        path = self._path(track)
        try:
            self.folder.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(asdict(lyrics), ensure_ascii=False))
            tmp.replace(path)
        except OSError as err:
            print(f"Could not save lyrics: {err}", file=sys.stderr)
