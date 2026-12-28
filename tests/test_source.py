import hashlib
import json

import pytest

from scripts.source import fetch, parse


def test_first_customer_message_only():
    row = {
        "id": "x",
        "messages": [
            {"role": "customer", "content": "erro"},
            {"role": "agent", "content": "solução"},
        ],
        "metadata": {"intent": "suporte_tecnico"},
    }
    assert parse(json.dumps(row).encode(), "test") == [
        {"id": "x", "text": "erro", "label": "suporte_tecnico"}
    ]


@pytest.mark.parametrize("bad", [b"", b"{", b"{}", b'{"messages":[]}'])
def test_bad_schema(bad):
    with pytest.raises(ValueError, match="origem.jsonl"):
        parse(bad, "origem.jsonl")


@pytest.mark.parametrize(
    "role,text,label",
    [("customer", "texto", ""), ("customer", " ", "outros"), ("agent", "oi", "outros")],
)
def test_bad_fields(role, text, label):
    row = {"id": "1", "messages": [{"role": role, "content": text}], "metadata": {"intent": label}}
    with pytest.raises(ValueError, match="linha 1"):
        parse(json.dumps(row).encode(), "origem")


def test_rejects_corrupted_cache(tmp_path):
    path = tmp_path / "train.jsonl"
    path.write_bytes(b"abc")
    assert fetch(path, hashlib.sha256(b"abc").hexdigest()) == b"abc"
    with pytest.raises(ValueError, match="SHA-256"):
        fetch(path, "wrong")
