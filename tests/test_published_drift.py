import json
import re
from pathlib import Path

import pytest

from scripts.prepare_data import DATA


def embedded():
    html = Path("reports/drift.html").read_text(encoding="utf8")
    parts = re.findall(r"^\s*var (?:additional_graphs_)?metric_\w+ = (.*);$", html, re.M)
    assert len(parts) == 2
    return [json.loads(part) for part in parts]


def test_published_report_is_self_contained():
    html = Path("reports/drift.html").read_text(encoding="utf8")
    summary = json.loads(Path("reports/drift.json").read_bytes())
    assert summary["controle"]["sinais"] == 0 and summary["simulacao"]["sinais"] == 4
    assert "Drift detectado · 4/4" in html and "Sem alerta · 0/4" in html
    assert not re.search(r'<(?:script|iframe|link|img)\b[^>]+(?:src|href)="https?:', html)
    data = json.dumps(embedded(), ensure_ascii=False)
    assert not re.search(r"[\w.+-]+@[\w.-]+\.\w+", data)
    assert summary["modelo_versao"] not in html
    assert all(k in data for k in summary["simulacao"]["colunas"])


@pytest.mark.integration
def test_published_widgets_do_not_contain_messages_or_ids():
    values = set()

    def collect(value):
        if isinstance(value, dict):
            values.update(value)
            for item in value.values():
                collect(item)
        elif isinstance(value, list):
            for item in value:
                collect(item)
        elif isinstance(value, str):
            values.add(value)

    collect(embedded())
    content = "\n".join(values).casefold()
    for name in ("train", "validation", "test"):
        for line in (DATA / f"{name}.jsonl").read_bytes().splitlines():
            row = json.loads(line)
            if row["id"] in values or row["text"].casefold() in content:
                pytest.fail("Identificador ou chamado encontrado nos dados do relatório.")
