from paroles.core.matching import normalize
from paroles.core.models import ServiceError
from paroles.services.http import fetch_json

URL = "https://translate.googleapis.com/translate_a/single"
MAX_CHUNK = 1500  # characters per request


class GoogleTranslator:
    """Google Translate's free web endpoint. Unofficial: it may change or be limited."""

    def __init__(self, target="en"):
        self.target = target

    def translate(self, lines):
        out = [""] * len(lines)
        for chunk in self._chunks(lines):
            for i, text in zip(chunk, self._translate_chunk([lines[i] for i in chunk])):
                out[i] = "" if normalize(text) == normalize(lines[i]) else text
        return out

    @staticmethod
    def _chunks(lines):
        """Yield groups of line numbers, so each request keeps lines in context."""
        chunk, size = [], 0
        for i, line in enumerate(lines):
            if not any(c.isalpha() for c in line):
                continue
            if chunk and size + len(line) > MAX_CHUNK:
                yield chunk
                chunk, size = [], 0
            chunk.append(i)
            size += len(line) + 1
        if chunk:
            yield chunk

    def _translate_chunk(self, lines):
        translated, language = self._request("\n".join(lines))
        if language == self.target:
            return [""] * len(lines)
        out = [line.strip() for line in translated.split("\n")]
        if len(out) == len(lines):
            return out
        if len(lines) == 1:
            return [" ".join(out)]
        # Lines were merged: retry in halves so each stays next to its original.
        half = len(lines) // 2
        return self._translate_chunk(lines[:half]) + self._translate_chunk(lines[half:])

    def _request(self, text):
        """Return (translation, detected language)."""
        reply = fetch_json(URL, {"client": "gtx", "sl": "auto", "tl": self.target, "dt": "t"},
                           form={"q": text})
        try:
            return "".join(part[0] or "" for part in reply[0] or []), reply[2]
        except (LookupError, TypeError) as err:
            raise ServiceError("Unexpected reply from Google Translate") from err
