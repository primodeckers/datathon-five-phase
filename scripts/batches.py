import json
from pathlib import Path

from sklearn.model_selection import train_test_split

from app.text import group_key
from scripts.prepare_data import DATA, read_split


def batches(seed: int, directory: Path = DATA) -> tuple[list[str], list[str]]:
    manifest = json.loads((directory / "manifest.json").read_bytes())
    texts, labels = read_split("train", manifest, directory)
    keys = {group_key(t) for t in texts}
    if "" in keys or len(keys) != len(texts):
        raise ValueError("Treino com grupos repetidos ou vazios.")
    reference, control = train_test_split(texts, test_size=0.5, stratify=labels, random_state=seed)
    return reference, control
