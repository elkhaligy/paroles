"""Reads LRC, the text format for timed lyrics: "[01:23.45] Words"."""
import re

from paroles.domain.lyrics import LyricLine

_LINE_TIME = re.compile(r"\[(\d+):(\d+(?:[.:]\d+)?)\]")
_WORD_TIME = re.compile(r"<\d+:\d+(?:\.\d+)?>")


def parse_lrc(lrc_text: str) -> list[LyricLine]:
    """Return the lines in the order they are sung. A repeated line may carry several times."""
    lines = []
    for raw_line in lrc_text.splitlines():
        start_times, text_start = [], 0
        while time_match := _LINE_TIME.match(raw_line, text_start):
            minutes, seconds = time_match.groups()
            start_times.append(int(minutes) * 60 + float(seconds.replace(":", ".")))
            text_start = time_match.end()
        text = _WORD_TIME.sub("", raw_line[text_start:]).strip()
        lines += [LyricLine(text, start_seconds) for start_seconds in start_times]
    return sorted(lines, key=lambda line: line.start_seconds)
