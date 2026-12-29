import csv
import os
from pathlib import Path

import pytest
from pypdf import PdfReader

from app.embeddings import Encoder
from app.index import Index
from app.manual import pages
from app.retrieval import eligible
from app.source import FILENAME, SHA256
from scripts.evaluate_chat import expected_pages


@pytest.mark.integration
def test_official_guide_matches_annotations():
    path = Path(os.getenv("ARTIFACT_DIR", "artifacts")) / FILENAME
    assert len(PdfReader(path).pages) == 113
    source = pages(path)
    assert all(p.manual_id == SHA256 for p in source)
    texts = {p.pagina: p.text for p in source}
    assert len(texts) == 82
    assert 56 not in texts and 71 not in texts
    for name in ["dev", "final", "reserva", "reset"]:
        with Path(f"tests/cases/{name}.csv").open(encoding="utf8") as file:
            for case in csv.DictReader(file, delimiter=";"):
                for page in expected_pages(case):
                    assert case["fato"].casefold() in texts[page].casefold(), case["id"]


@pytest.mark.integration
def test_distinguishes_immediate_and_scheduled_reboot():
    root = Path(os.getenv("ARTIFACT_DIR", "artifacts"))
    index = Index(root, Encoder(root / "e5"))
    for question, expected in [
        ("como reiniciar o roteador?", {99, 101}),
        ("como agendar o reinício do roteador?", {94}),
        ("como trocar a senha do wi-fi?", {35}),
        ("por quanto tempo eu aperto o botão reset para restaurar o roteador?", {9}),
        ("por quantos segundos devo segurar o botão de reset do roteador?", {9}),
        ("como faço para restaurar as configurações de fábrica do roteador?", {83}),
    ]:
        assert eligible(question, index.search(question))[0].pagina in expected
