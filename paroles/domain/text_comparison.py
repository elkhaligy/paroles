import unicodedata


def comparable_text(text: str) -> str:
    """Letters and digits only, without accents or capitals: "Été !" becomes "ete"."""
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    return "".join(character for character in decomposed if character.isalnum())
