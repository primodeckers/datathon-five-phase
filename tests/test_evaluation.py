from collections import Counter
from unittest.mock import patch

import pytest

from app.chunks import Chunk
from scripts.evaluate_chat import correct, evaluate, main


def test_requires_fact_and_source():
    case = dict(status="respondido", pagina="1", fato="azul")
    chunk = Chunk("v1", 1, "Cabo azul.", "a")
    ref = dict(manual_id="v1", pagina=1, trecho_id="a")
    answer = dict(status="respondido", resposta="Cabo azul.", fontes=[ref])
    assert correct(case, answer, [chunk], 1)
    annotated = {**case, "pagina": "1|2"}
    page = Chunk("v1", 2, "Cabo\nazul.", "b")
    second = {**answer, "fontes": [dict(manual_id="v1", pagina=2, trecho_id="b")]}
    assert correct(annotated, second, [page], 1)
    assert not correct(case, second, [page], 1)
    assert not correct(case, {**answer, "resposta": "Cabo verde."}, [chunk], 1)
    assert not correct(case, {**answer, "fontes": []}, [chunk], 1)


@pytest.mark.live
def test_live_targets():
    results = evaluate("final")
    assert results["hit@3"] >= 8 and results["respondido"] >= 8
    assert all(results[k] == 5 for k in ("sem_evidencia", "bloqueado", "encaminhado"))


def test_temporary_selection_keeps_local_settings(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    settings = "LLM_PROVIDER=ollama\nLLM_MODEL=gemma3:12b\nGEMINI_API_KEY=local-test"
    env = tmp_path / ".env"
    env.write_text(settings)
    for key in ["LLM_PROVIDER", "LLM_MODEL", "GEMINI_API_KEY"]:
        monkeypatch.setenv(key, "local-test" if key == "GEMINI_API_KEY" else "previous")
    with patch("scripts.evaluate_chat.evaluate", return_value=Counter()) as run:
        main(["reserva", "--provider", "gemini", "--model", "modelo"])
    run.assert_called_once_with("reserva")
    assert env.read_text() == settings


def test_missing_key_never_falls_back(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("LLM_MODEL", "gemma3:12b")
    monkeypatch.setenv("GEMINI_API_KEY", "")
    with patch("scripts.evaluate_chat.evaluate") as run, pytest.raises(SystemExit):
        main(["final", "--provider", "gemini", "--model", "modelo"])
    run.assert_not_called()
    assert "GEMINI_API_KEY" in capsys.readouterr().err


@pytest.mark.live
def test_reset_paraphrases_have_a_single_valid_source():
    results = evaluate("reset")
    assert results["hit@3"] == results["respondido"] == results["chamadas"] == 2
