import csv
import os
from pathlib import Path

import pytest
from pypdf import PdfReader

from app.manual import pages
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
    for name in ["dev", "final"]:
        with Path(f"tests/cases/{name}.csv").open(encoding="utf8") as file:
            for case in csv.DictReader(file, delimiter=";"):
                for page in expected_pages(case):
                    assert case["fato"] in texts[page], case["id"]
