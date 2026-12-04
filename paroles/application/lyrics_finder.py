from paroles.application.ports import LyricsLibrary
from paroles.domain.lyrics import Lyrics
from paroles.domain.song_matching import (choose_best_lyrics, remove_version_from_title,
                                          usable_lyrics)
from paroles.domain.track import Track


class LyricsFinder:
    """Track in, its best lyrics out."""

    def __init__(self, library: LyricsLibrary):
        self._library = library

    def find(self, track: Track) -> Lyrics | None:
        """Return None if the library has none. May raise ServiceUnavailable."""
        exact_candidate = self._library.find_exact(track)
        exact_lyrics = usable_lyrics(exact_candidate, track) if exact_candidate else None
        if exact_lyrics and exact_lyrics.is_timed:
            return exact_lyrics

        candidates = self._library.search(remove_version_from_title(track.title), track.artist)
        searched_lyrics = choose_best_lyrics(candidates, track)
        if searched_lyrics and searched_lyrics.is_timed:
            return searched_lyrics
        return exact_lyrics or searched_lyrics
