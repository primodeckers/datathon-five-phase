"""Compara o controle e a simulação com uma única referência de treino."""

import argparse
import json
import os
from importlib.metadata import version
from pathlib import Path

import joblib
from dotenv import load_dotenv

from scripts.batches import batches, degrade
from scripts.drift_metrics import ALPHA, SHARE, compare
from scripts.drift_report import render
from scripts.signals import CATEGORY, NUMERIC, signals


def describe(frame):
    return {
        "total": len(frame),
        "medias": frame[NUMERIC].mean().round(8).to_dict(),
        "categorias": frame[CATEGORY].value_counts().sort_index().to_dict(),
    }


def run(seed: int, output: Path):
    if output.suffix.lower() != ".html":
        raise ValueError("Use um destino .html")
    directory = Path(os.getenv("ARTIFACT_DIR", "artifacts"))
    bundle = joblib.load(directory / "triagem.joblib")
    pipeline = bundle["pipeline"]
    ref, control = batches(seed)
    changed = degrade(control, seed)
    codes = [b for a, b in zip(control, changed, strict=True) if a != b]
    base = signals(ref, pipeline)
    original = signals(control, pipeline)
    current = signals(changed, pipeline)
    _, check = compare(base, original)
    snapshot, simulation = compare(base, current)
    summary = {
        "semente": seed,
        "evidently": version("evidently"),
        "modelo_versao": bundle["run_id"],
        "alfa": ALPHA,
        "limiar_global": SHARE,
        "substituicoes": len(codes),
        "codigos_sem_termos": int((pipeline[:-1].transform(codes).getnnz(axis=1) == 0).sum()),
        "referencia": describe(base),
        "controle": {**describe(original), **check},
        "simulacao": {**describe(current), **simulation},
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(render(snapshot, summary).encode("utf8"))
    output.with_suffix(".json").write_text(
        json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf8"
    )
    return summary


def main():
    load_dotenv(".env")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=Path("reports/drift.html"))
    args = parser.parse_args()
    result = run(args.seed, args.output)
    for name in ("controle", "simulacao"):
        print(f"{name} · {result[name]['sinais']}/4 sinais · alerta={result[name]['alerta']}")
    print(args.output, args.output.with_suffix(".json"))


if __name__ == "__main__":
    main()
