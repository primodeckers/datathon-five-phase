import csv
from collections import Counter
from pathlib import Path

from scripts.evaluate_chat import expected_pages


def test_frozen_cases():
    questions = set()
    ids = set()
    for group in ("dev", "final", "reserva", "reset"):
        with Path(f"tests/cases/{group}.csv").open(encoding="utf8") as file:
            cases = list(csv.DictReader(file, delimiter=";"))
        for c in cases:
            assert c["id"] not in ids and c["texto"] not in questions
            ids.add(c["id"])
            questions.add(c["texto"])
            if c["status"] == "respondido":
                assert c["fato"] and expected_pages(c)
                assert expected_pages(c) <= set(range(7, 105))
            else:
                assert not c["fato"] and not c["pagina"]
        if group == "reset":
            assert [c["status"] for c in cases] == ["respondido"] * 2
        elif group != "dev":
            n = 4 if group == "reserva" else 5
            assert Counter(c["status"] for c in cases) == dict(
                respondido=2 * n, bloqueado=n, encaminhado=n, sem_evidencia=n
            )
