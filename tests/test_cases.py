import csv
from collections import Counter
from pathlib import Path

from scripts.build_manual import PAGES


def test_frozen_cases():
    questions = set()
    ids = set()
    for group in ("dev", "final"):
        with Path(f"tests/cases/{group}.csv").open(encoding="utf8") as file:
            cases = list(csv.DictReader(file, delimiter=";"))
        for c in cases:
            assert c["id"] not in ids and c["texto"] not in questions
            ids.add(c["id"])
            questions.add(c["texto"])
            if c["status"] == "respondido":
                assert c["fato"] and c["fato"] in " ".join(PAGES[int(c["pagina"]) - 1][1:])
            else:
                assert not c["fato"] and not c["pagina"]
    assert Counter(c["status"] for c in cases) == dict(
        respondido=10, bloqueado=5, encaminhado=5, sem_evidencia=5
    )
