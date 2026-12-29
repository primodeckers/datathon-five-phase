import hashlib
import json

import pytest

from scripts.batches import batches


def training(directory, texts):
    data = "".join(json.dumps({"text": t, "label": t[0]}) + "\n" for t in texts).encode()
    (directory / "train.jsonl").write_bytes(data)
    manifest = {"splits": {"train": {"sha256": hashlib.sha256(data).hexdigest()}}}
    (directory / "manifest.json").write_text(json.dumps(manifest), encoding="utf8")


def test_only_train_is_needed_for_stratified_batches(tmp_path):
    texts = [f"{label} {i}" for label in "ab" for i in range(10)]
    training(tmp_path, texts)
    ref, control = batches(42, tmp_path)
    assert (ref, control) == batches(42, tmp_path)
    assert set(ref).isdisjoint(control)
    assert sorted(ref + control) == sorted(texts)
    assert sum(t.startswith("a") for t in ref) == 5
    assert batches(10, tmp_path) != (ref, control)


def test_reject_normalized_overlap(tmp_path):
    training(tmp_path, ["Reinicie", "reinicie!"])
    with pytest.raises(ValueError, match="repetidos"):
        batches(42, tmp_path)
