import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from sklearn.model_selection import train_test_split

from app.text import clean_text, group_key
from scripts.source import HASHES, REVISION, load_source

DATA = Path("data/processed")


def partition(rows: list[dict], seed: int) -> tuple[dict, dict]:
    groups = defaultdict(list)
    ids = Counter(row["id"] for row in rows)
    for row in rows:
        groups[group_key(row["text"])].append(row)

    kept = []
    rejected = Counter()
    for key, group in sorted(groups.items()):
        if not key or any(ids[r["id"]] > 1 for r in group):
            rejected["invalid_or_reused_id"] += len(group)
        elif len({r["label"] for r in group}) > 1:
            rejected["conflicting_labels"] += len(group)
        else:
            row = min(group, key=lambda r: r["id"])
            kept.append({**row, "text": clean_text(row["text"])})
            rejected["duplicate"] += len(group) - 1

    def split(items, fraction):
        return train_test_split(
            items, test_size=fraction, random_state=seed, stratify=[r["label"] for r in items]
        )

    train, rest = split(kept, 0.30)
    validation, test = split(rest, 0.50)
    return {"train": train, "validation": validation, "test": test}, dict(rejected)


def prepare(root: Path, seed: int) -> dict:
    rows = load_source(root / "raw")
    splits, rejected = partition(rows, seed)
    output = root / "processed"
    output.mkdir(parents=True, exist_ok=True)
    manifest = {
        "revision": REVISION,
        "sources": HASHES,
        "seed": seed,
        "rows": len(rows),
        "rejected": rejected,
        "splits": {},
    }
    for name, records in splits.items():
        content = "".join(
            json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in records
        ).encode()
        (output / f"{name}.jsonl").write_bytes(content)
        manifest["splits"][name] = {
            "rows": len(records),
            "labels": dict(Counter(r["label"] for r in records)),
            "sha256": hashlib.sha256(content).hexdigest(),
        }
    (output / "manifest.json").write_bytes(json.dumps(manifest, sort_keys=True, indent=2).encode())
    return manifest


def read_split(name: str, manifest: dict, directory: Path = DATA) -> tuple[list, list]:
    content = (directory / f"{name}.jsonl").read_bytes()
    if hashlib.sha256(content).hexdigest() != manifest["splits"][name]["sha256"]:
        raise ValueError(f"Conjunto alterado: {name}")
    rows = [json.loads(line) for line in content.splitlines()]
    return [r["text"] for r in rows], [r["label"] for r in rows]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    print(json.dumps(prepare(Path("data"), parser.parse_args().seed), indent=2))
