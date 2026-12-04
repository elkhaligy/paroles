from bisect import bisect_right
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class LyricLine:
    text: str  # empty for an instrumental gap
    start_seconds: float | None = None  # None when the song has no timing
    translation: str = ""  # empty when the line needs none


@dataclass(frozen=True)
class Lyrics:
    lines: tuple[LyricLine, ...]
    is_translated: bool = False

    @property
    def is_timed(self) -> bool:
        return bool(self.lines) and self.lines[0].start_seconds is not None

    def with_translations(self, translations: list[str]) -> "Lyrics":
        lines = tuple(replace(line, translation=translation)
                      for line, translation in zip(self.lines, translations, strict=True))
        return Lyrics(lines, is_translated=True)

    def has_same_original_as(self, other: "Lyrics") -> bool:
        """True when only the translations can differ."""
        return ([(line.text, line.start_seconds) for line in self.lines]
                == [(line.text, line.start_seconds) for line in other.lines])

    def line_index_at(self, position_seconds: float) -> int | None:
        """The line being sung, or None before the first line or without timing."""
        if not self.is_timed:
            return None
        lines_started = bisect_right(self.lines, position_seconds,
                                     key=lambda line: line.start_seconds)
        return lines_started - 1 if lines_started else None
