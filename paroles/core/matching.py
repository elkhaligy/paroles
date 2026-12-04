"""Parse lyrics files and decide which search result fits a track."""
import re
import unicodedata

from paroles.core.models import Lyrics

SYNC_TOLERANCE = 4  # seconds a recording may differ before its timings are useless

_STAMP = re.compile(r"\[(\d+):(\d+(?:[.:]\d+)?)\]")
_WORD_STAMP = re.compile(r"<\d+:\d+(?:\.\d+)?>")
_VERSION = (r"remaster|version|edit|live|mono|stereo|mix|feat\.?|ft\.?|with|avec|"
            r"bonus|acoustic|acoustique|deluxe|from")


def parse_lrc(text):
    """Return [(seconds, text)] in time order. A line may carry several stamps."""
    out = []
    for raw in text.splitlines():
        stamps, pos = [], 0
        while m := _STAMP.match(raw, pos):
            stamps.append(int(m[1]) * 60 + float(m[2].replace(":", ".")))
            pos = m.end()
        words = _WORD_STAMP.sub("", raw[pos:]).strip()
        out += [(t, words) for t in stamps]
    return sorted(out, key=lambda item: item[0])


def clean_title(title):
    """Drop suffixes like ' - Remastered 2011' and '(feat. X)'."""
    title = re.sub(rf"\s*[(\[][^)\]]*\b(?:{_VERSION})\b[^)\]]*[)\]]", "", title, flags=re.I)
    title = re.sub(rf"\s+-\s+.*\b(?:{_VERSION}|remastered|remasterisé)\b.*$", "", title, flags=re.I)
    return title.strip()


def normalize(text):
    text = unicodedata.normalize("NFKD", text.casefold())
    return "".join(c for c in text if c.isalnum())


def to_lyrics(record, track):
    """Convert an LRCLIB record, ignoring timings made for a different recording."""
    same_length = (not track.duration
                   or abs((record.get("duration") or 0) - track.duration) <= SYNC_TOLERANCE)
    synced = parse_lrc(record.get("syncedLyrics") or "")
    if synced and same_length:
        return Lyrics([w for _, w in synced], [t for t, _ in synced])
    plain = record.get("plainLyrics") or "\n".join(w for _, w in synced)
    lines = [line.strip() for line in plain.strip().splitlines()]
    return Lyrics(lines) if any(lines) else None


def pick(records, track):
    """Best search result: right song and artist, then synced, then closest length."""
    title, artist = normalize(clean_title(track.title)), normalize(track.artist)
    best = None
    for r in records:
        r_artist = normalize(r.get("artistName") or "")
        if normalize(clean_title(r.get("trackName") or "")) != title:
            continue
        if not r_artist or not artist or (artist not in r_artist and r_artist not in artist):
            continue
        lyrics = to_lyrics(r, track)
        if lyrics:
            rank = (lyrics.times is None, abs((r.get("duration") or 0) - track.duration))
            if best is None or rank < best[0]:
                best = (rank, lyrics)
    return best[1] if best else None
