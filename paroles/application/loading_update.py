from dataclasses import dataclass
from enum import Enum, auto

from paroles.domain.lyrics import Lyrics


class LoadingStep(Enum):
    SEARCHING = auto()
    NOT_FOUND = auto()
    LIBRARY_UNAVAILABLE = auto()
    FOUND = auto()
    TRANSLATED = auto()
    TRANSLATION_FAILED = auto()


@dataclass(frozen=True)
class LoadingUpdate:
    step: LoadingStep
    lyrics: Lyrics | None = None  # set for FOUND, TRANSLATED and TRANSLATION_FAILED
