import unittest

from paroles.application.lyrics_translator import MAX_BATCH_CHARACTERS, LyricsTranslator
from paroles.application.ports import TranslatedText
from paroles.domain.lyrics import LyricLine, Lyrics


class FakeTextTranslator:
    def __init__(self, translate_text, source_language="fr"):
        self.translate_text, self.source_language = translate_text, source_language
        self.received_texts = []

    def translate(self, text, target_language):
        self.received_texts.append(text)
        return TranslatedText(self.translate_text(text), self.source_language)


def translate_each_line(text):
    return "\n".join(f"EN {line}" for line in text.split("\n"))


def translations(texts, text_translator):
    lyrics = Lyrics(tuple(LyricLine(text) for text in texts))
    translated = LyricsTranslator(text_translator, "en").translate(lyrics)
    return [line.translation for line in translated.lines]


class LyricsTranslatorTests(unittest.TestCase):
    def test_lines_are_sent_together_and_gaps_are_left_out(self):
        translator = FakeTextTranslator(translate_each_line)
        self.assertEqual(translations(["un", "", "deux"], translator), ["EN un", "", "EN deux"])
        self.assertEqual(translator.received_texts, ["un\ndeux"])

    def test_merged_lines_stay_next_to_their_original(self):
        translator = FakeTextTranslator(lambda text: translate_each_line(text).replace("\n", " "))
        self.assertEqual(translations(["un", "deux", "trois"], translator),
                         ["EN un", "EN deux", "EN trois"])

    def test_long_lyrics_are_split_into_batches(self):
        translator = FakeTextTranslator(translate_each_line)
        texts = ["mot " * 25] * 40
        self.assertEqual(len(translations(texts, translator)), 40)
        self.assertGreater(len(translator.received_texts), 1)
        self.assertLessEqual(max(map(len, translator.received_texts)), MAX_BATCH_CHARACTERS)

    def test_song_already_in_the_target_language(self):
        translator = FakeTextTranslator(translate_each_line, source_language="en")
        self.assertEqual(translations(["hello"], translator), [""])

    def test_translation_equal_to_the_original_is_hidden(self):
        self.assertEqual(translations(["La la la!"], FakeTextTranslator(str.lower)), [""])
