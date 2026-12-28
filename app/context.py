from dataclasses import replace

from app.chunks import Chunk
from app.guards import unsafe
from app.text import clean_text, mask


class Blocked(Exception):
    pass


def generate(provider, question: str, chunks: list[Chunk]):
    question = clean_text(question)
    evidence = [replace(c, text=mask(c.text)) for c in chunks]
    if unsafe(question) or any(unsafe(c.text, manual=True) for c in evidence):
        raise Blocked
    payload = {
        "pergunta": question,
        "trechos": [{"id": c.trecho_id, "texto": c.text} for c in evidence],
    }
    return provider(payload), evidence
