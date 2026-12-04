"""Decide which lyrics found in a library belong to a track."""
import re
from dataclasses import dataclass

from paroles.domain.lyrics import Lyrics
from paroles.domain.text_comparison import comparable_text
from paroles.domain.track import Track

# Recordings that differ by more than this are different versions, so timing won't fit.
MAX_DURATION_DIFFERENCE_SECONDS = 4

_VERSION_WORDS = (r"remaster|remastered|remasterisé|version|edit|live|mono|stereo|mix|feat\.?|"
                  r"ft\.?|with|avec|bonus|acoustic|acoustique|deluxe|from")
_VERSION_IN_BRACKETS = re.compile(rf"\s*[(\[][^)\]]*\b(?:{_VERSION_WORDS})\b[^)\]]*[)\]]", re.I)
_VERSION_AFTER_DASH = re.compile(rf"\s+-\s+.*\b(?:{_VERSION_WORDS})\b.*$", re.I)


@dataclass(frozen=True)
class LyricsCandidate:
    """Lyrics from a library that may or may not belong to the track."""
    title: str
    artist: str
    duration_seconds: float
    timed_lyrics: Lyrics | None
    untimed_lyrics: Lyrics | None


def remove_version_from_title(title: str) -> str:
    """Turn "Song - Remastered 2011" or "Song (feat. X)" into "Song"."""
    return _VERSION_AFTER_DASH.sub("", _VERSION_IN_BRACKETS.sub("", title)).strip()


def usable_lyrics(candidate: LyricsCandidate, track: Track) -> Lyrics | None:
    """The candidate's timed lyrics if their timing fits the track, else the untimed ones."""
    if candidate.timed_lyrics and _has_same_duration(candidate, track):
        return candidate.timed_lyrics
    return candidate.untimed_lyrics


def choose_best_lyrics(candidates: list[LyricsCandidate], track: Track) -> Lyrics | None:
    """Prefer timed lyrics, then the closest duration. Other songs are ignored."""
    matches = []
    for candidate in candidates:
        lyrics = usable_lyrics(candidate, track)
        if lyrics and _is_same_song(candidate, track):
            matches.append((not lyrics.is_timed, _duration_difference(candidate, track), lyrics))
    if not matches:
        return None
    return min(matches, key=lambda match: match[:2])[2]


def _is_same_song(candidate: LyricsCandidate, track: Track) -> bool:
    candidate_title = comparable_text(remove_version_from_title(candidate.title))
    track_title = comparable_text(remove_version_from_title(track.title))
    candidate_artist = comparable_text(candidate.artist)
    track_artist = comparable_text(track.artist)
    if not candidate_artist or not track_artist:
        return False
    is_same_artist = track_artist in candidate_artist or candidate_artist in track_artist
    return candidate_title == track_title and is_same_artist


def _has_same_duration(candidate: LyricsCandidate, track: Track) -> bool:
    if not track.duration_seconds:
        return True
    return _duration_difference(candidate, track) <= MAX_DURATION_DIFFERENCE_SECONDS


def _duration_difference(candidate: LyricsCandidate, track: Track) -> float:
    return abs(candidate.duration_seconds - track.duration_seconds)
