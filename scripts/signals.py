"""Transforma chamados em sinais de distribuição sem carregar o serviço de chat."""

import pandas as pd

from app.text import clean_text
from scripts.source import LABELS

NUMERIC = ["caracteres", "palavras", "fracao_digitos"]
CATEGORY = "categoria_prevista"


def signals(texts: list[str], pipeline) -> pd.DataFrame:
    normalized = [clean_text(t) for t in texts]
    if not normalized or not all(normalized):
        raise ValueError("O lote deve conter chamados não vazios.")
    classes = list(pipeline.predict(normalized))
    if not set(classes).issubset(LABELS):
        raise ValueError("Categoria fora do contrato da triagem.")
    return pd.DataFrame(
        {
            "caracteres": [len(t) for t in normalized],
            "palavras": [len(t.split()) for t in normalized],
            "fracao_digitos": [sum(c.isdigit() for c in t) / len(t) for t in normalized],
            CATEGORY: classes,
        }
    )
