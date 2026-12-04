from paroles.services.ports import ServiceUnavailable, TranslatedText
from paroles.repositories.json_request import request_json

# Free and needs no key, but unofficial: Google may change or limit it.
TRANSLATE_URL = "https://translate.googleapis.com/translate_a/single"


class GoogleTextTranslator:
    """TextTranslator backed by Google Translate."""

    def translate(self, text: str, target_language: str) -> TranslatedText:
        answer = request_json(
            TRANSLATE_URL,
            {"client": "gtx", "sl": "auto", "tl": target_language, "dt": "t"},
            form={"q": text})
        try:
            # The answer is [[[translated, original, …], …], …, detected language, …].
            sentences, source_language = answer[0] or [], answer[2]
            translated_text = "".join(sentence[0] or "" for sentence in sentences)
        except (LookupError, TypeError) as error:
            raise ServiceUnavailable("Unexpected answer from Google Translate") from error
        return TranslatedText(translated_text, source_language)
