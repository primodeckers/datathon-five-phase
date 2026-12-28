import re
import unicodedata

from app.chunks import Chunk

MIN_SCORE = 0.86
# Exigir um assunto do guia. Só "roteador" ou "Wi-Fi" costuma dar cosseno alto.
TOPICS = (
    r"instala\w*|wan|cabo",
    r"conexa\w*|caiu|queda|reconect\w*",
    r"vermelh\w*",
    r"reinici\w*|desliga\w*",
    r"senha\w*",
    r"ssid|nome",
    r"alcance|sinal|comodo\w*",
    r"painel|administrativ\w*",
)


def topics(text: str):
    text = unicodedata.normalize("NFD", text.lower()).encode("ascii", "ignore").decode()
    return {pattern for pattern in TOPICS if re.search(rf"\b(?:{pattern})\b", text)}


def eligible(question: str, hits: list[tuple[Chunk, float]]) -> list[Chunk]:
    intent = topics(question)
    return [c for c, score in hits if score >= MIN_SCORE and intent & topics(c.text)]
