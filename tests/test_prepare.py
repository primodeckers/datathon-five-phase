import pytest

from app.text import group_key
from scripts.prepare_data import partition, prepare, read_split


def samples():
    return [{"id": str(n), "text": f"Teste {n}", "label": str(n % 2)} for n in range(100)]


def test_splits_are_disjoint_stable_and_stratified():
    rows = samples() + [
        {"id": "dup", "text": "Téste 1!", "label": "1"},
        {"id": "conflict", "text": "teste 2", "label": "1"},
        {"id": "4", "text": "diferente", "label": "1"},
    ]
    splits, removed = partition(rows, 42)
    assert (splits, removed) == partition(rows[::-1], 42)
    assert removed == {"duplicate": 1, "conflicting_labels": 2, "invalid_or_reused_id": 2}
    keys = [group_key(row["text"]) for part in splits.values() for row in part]
    assert len(keys) == len(set(keys)) == 98
    for part in splits.values():
        assert {r["label"] for r in part} == {"0", "1"}


def test_manifest_detects_tampering(monkeypatch, tmp_path):
    monkeypatch.setattr("scripts.prepare_data.load_source", lambda _: samples())
    manifest = prepare(tmp_path, 42)
    directory = tmp_path / "processed"
    assert len(read_split("train", manifest, directory)[0]) == 70 + manifest["domain_train_only"]
    assert len(read_split("test", manifest, directory)[0]) == 15
    (directory / "train.jsonl").write_bytes(b"changed")
    with pytest.raises(ValueError, match="alterado"):
        read_split("train", manifest, directory)


def test_domain_cannot_repeat_an_evaluation_example():
    from scripts.prepare_data import extend_training

    splits = {"train": [], "test": [{"text": "Conexão!"}]}
    with pytest.raises(ValueError, match="duplicado"):
        extend_training(splits, {"suporte_tecnico": ["conexao"]})
