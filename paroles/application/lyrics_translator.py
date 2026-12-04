from collections.abc import Iterator

from paroles.application.ports import TextTranslator
from paroles.domain.lyrics import Lyrics
from paroles.domain.text_comparison import comparable_text

MAX_BATCH_CHARACTERS = 1500


class LyricsTranslator:
    """Lyrics in, the same lyrics with a translation on each line out.

    Lines are sent in batches, so the translator sees each one in context.
    """

    def __init__(self, text_translator: TextTranslator, target_language: str):
        self._text_translator = text_translator
        self._target_language = target_language

    def translate(self, lyrics: Lyrics) -> Lyrics:
        """May raise ServiceUnavailable."""
        texts = [line.text for line in lyrics.lines]
        translations = [""] * len(texts)
        for line_numbers in _split_into_batches(texts):
            batch = [texts[number] for number in line_numbers]
            for number, translation in zip(line_numbers, self._translate_batch(batch)):
                if comparable_text(translation) != comparable_text(texts[number]):
                    translations[number] = translation
        return lyrics.with_translations(translations)

    def _translate_batch(self, texts: list[str]) -> list[str]:
        """Return exactly one translation per text."""
        translated = self._text_translator.translate("\n".join(texts), self._target_language)
        if translated.source_language == self._target_language:
            return [""] * len(texts)
        translations = [line.strip() for line in translated.text.split("\n")]
        if len(translations) == len(texts):
            return translations
        if len(texts) == 1:
            return [" ".join(translations)]
        # The translator merged or split lines. Smaller batches bring them back in step.
        middle = len(texts) // 2
        return self._translate_batch(texts[:middle]) + self._translate_batch(texts[middle:])


def _split_into_batches(texts: list[str]) -> Iterator[list[int]]:
    """Yield line numbers grouped by size, leaving out lines without words."""
    batch, batch_characters = [], 0
    for number, text in enumerate(texts):
        if not any(character.isalpha() for character in text):
            continue
        if batch and batch_characters + len(text) > MAX_BATCH_CHARACTERS:
            yield batch
            batch, batch_characters = [], 0
        batch.append(number)
        batch_characters += len(text) + 1  # the line break
    if batch:
        yield batch
