import re
import unicodedata

EMAIL = re.compile(r"[\w.+-]+@[\w.-]+\.\w+")
CPF = re.compile(r"(?<!\d)\d{3}\.?\d{3}\.?\d{3}-?\d{2}(?!\d)")
PHONE = re.compile(r"(?<!\d)(?:\+?55\s*)?(?:\(?\d{2}\)?[\s.-]*)?\d{4,5}[\s.-]?\d{4}(?!\d)")


def mask(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    for pattern in (EMAIL, CPF, PHONE):
        text = pattern.sub(" [dado] ", text)
    return " ".join(text.split())


def clean_text(text: str) -> str:
    """Normalização comum ao treino e à inferência local."""
    return mask(text).casefold()


def group_key(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", clean_text(text)) if c.isalnum())
