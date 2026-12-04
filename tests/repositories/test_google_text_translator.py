import unittest
from unittest.mock import patch

from paroles.services.ports import ServiceUnavailable, TranslatedText
from paroles.repositories import google_text_translator
from paroles.repositories.google_text_translator import GoogleTextTranslator


def translate_with_answer(answer):
    with patch.object(google_text_translator, "request_json", return_value=answer):
        return GoogleTextTranslator().translate("Un\nDeux", "en")


class GoogleTextTranslatorTests(unittest.TestCase):
    def test_sentences_are_joined(self):
        answer = [[["One\n", "Un\n"], ["Two", "Deux"]], None, "fr"]
        self.assertEqual(translate_with_answer(answer), TranslatedText("One\nTwo", "fr"))

    def test_unexpected_answers(self):
        for answer in ({}, [], [None], [[1], None, "fr"]):
            with self.subTest(answer=answer), self.assertRaises(ServiceUnavailable):
                translate_with_answer(answer)
