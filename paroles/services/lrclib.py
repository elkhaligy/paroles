from paroles.core.matching import clean_title, pick, to_lyrics
from paroles.services.http import fetch_json

API = "https://lrclib.net/api"
MISSING = (400, 404)


class LrclibSource:
    """Lyrics from the free LRCLIB library."""

    def find(self, track):
        exact = fetch_json(f"{API}/get", {
            "track_name": track.title, "artist_name": track.artist,
            "album_name": track.album, "duration": round(track.duration)}, missing=MISSING)
        found = to_lyrics(exact, track) if exact else None
        if found and found.times:
            return found
        results = fetch_json(f"{API}/search", {
            "track_name": clean_title(track.title), "artist_name": track.artist}, missing=MISSING)
        other = pick(results or [], track)
        return other if other and (other.times or not found) else found
