import pandas as pd
import pytest

from scripts.drift_metrics import compare


def test_global_threshold_and_per_column_detection():
    data = pd.DataFrame(
        {
            "caracteres": list(range(1, 101)),
            "palavras": list(range(1, 101)),
            "fracao_digitos": [0.0, 0.1] * 50,
            "categoria_prevista": ["compra", "outros"] * 50,
        }
    )
    _, control = compare(data, data.copy())
    assert not control["alerta"] and control["sinais"] == 0
    other = data.copy()
    other[["caracteres", "palavras"]] += 100
    _, shifted = compare(data, other)
    assert shifted["alerta"] and shifted["sinais"] == 2
    assert shifted["colunas"]["caracteres"]["alerta"]
    assert not shifted["colunas"]["categoria_prevista"]["alerta"]


def test_rejects_unexpected_columns():
    with pytest.raises(ValueError, match="Esquema"):
        compare(pd.DataFrame(), pd.DataFrame({"texto": ["não exportar"]}))
