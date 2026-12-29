import json
from pathlib import Path

import pytest

from scripts.drift import run


def test_require_html_destination(tmp_path):
    with pytest.raises(ValueError, match="html"):
        run(42, tmp_path / "invalid.txt")


@pytest.mark.integration
def test_drift_replays_decisions_and_scores(tmp_path):
    first = run(42, tmp_path / "first.html")
    second = run(42, tmp_path / "second.html")
    assert first == second == json.loads((tmp_path / "second.json").read_bytes())
    published = json.loads(Path("reports/drift.json").read_bytes())
    published["modelo_versao"] = first["modelo_versao"]
    for group in ("controle", "simulacao"):
        for score in published[group]["colunas"].values():
            score["p"] = pytest.approx(score["p"], rel=1e-10, abs=0)
    assert first == published
    assert first["referencia"]["total"] == 306
    assert first["controle"]["total"] == first["simulacao"]["total"] == 307
    assert first["substituicoes"] == 215
    assert not first["controle"]["alerta"] and first["simulacao"]["alerta"]
    for name in ["controle", "simulacao"]:
        for col, metric in first[name]["colunas"].items():
            assert metric["metodo"] == ("chisquare" if col == "categoria_prevista" else "ks")
            assert metric["alerta"] == (metric["p"] < first["alfa"])
    for stem in ["first", "second"]:
        html = (tmp_path / f"{stem}.html").read_text(encoding="utf8")
        assert "window.drawDashboard" in html and "categoria_prevista" in html
        assert "215 de 307 mensagens" in html
        assert "Sem alerta · 0/4" in html and "Drift detectado · 4/4" in html
