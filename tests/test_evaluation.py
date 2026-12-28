import pytest

from app.chunks import Chunk
from scripts.evaluate_chat import correct, evaluate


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
