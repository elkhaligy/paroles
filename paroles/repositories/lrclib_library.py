from paroles.domain.lyrics import LyricLine, Lyrics
from paroles.domain.song_matching import LyricsCandidate
from paroles.domain.track import Track
from paroles.repositories.json_request import request_json
from paroles.repositories.lrc_parser import parse_lrc

API_URL = "https://lrclib.net/api"
NOT_FOUND_CODES = (400, 404)


class LrclibLibrary:
    """LyricsLibrary backed by LRCLIB, a free online library."""

    def find_exact(self, track: Track) -> LyricsCandidate | None:
        record = request_json(f"{API_URL}/get", {
            "track_name": track.title,
            "artist_name": track.artist,
            "album_name": track.album,
            "duration": round(track.duration_seconds),
        }, not_found_codes=NOT_FOUND_CODES)
        return candidate_from_record(record) if record else None

    def search(self, title: str, artist: str) -> list[LyricsCandidate]:
        records = request_json(f"{API_URL}/search", {"track_name": title, "artist_name": artist},
                               not_found_codes=NOT_FOUND_CODES)
        return [candidate_from_record(record) for record in records or []]


def candidate_from_record(record: dict) -> LyricsCandidate:
    timed_lines = parse_lrc(record.get("syncedLyrics") or "")
    untimed_text = (record.get("plainLyrics")
                    or "\n".join(line.text for line in timed_lines)).strip()
    untimed_lines = [LyricLine(text.strip()) for text in untimed_text.splitlines()]
    return LyricsCandidate(
        title=record.get("trackName") or "",
        artist=record.get("artistName") or "",
        duration_seconds=record.get("duration") or 0,
        timed_lyrics=Lyrics(tuple(timed_lines)) if timed_lines else None,
        untimed_lyrics=Lyrics(tuple(untimed_lines)) if untimed_lines else None)
