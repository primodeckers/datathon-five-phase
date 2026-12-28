import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path

import joblib
import mlflow

from scripts.metrics import evaluate, majority
from scripts.prepare_data import DATA, read_split
from scripts.selection import select
from scripts.tracking import configure, log_scores, tracked


def check_candidate(scores, baseline):
    if scores["f1_macro"] <= baseline["f1_macro"] or scores["recall_technical"] <= 0:
        raise ValueError("Desempenho insuficiente na validação. Teste permanece fechado.")


def export(model, params, run_id, directory):
    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory) as temp:
        path = Path(temp) / "triagem.joblib"
        joblib.dump(
            {"pipeline": model, "threshold": params["threshold"], "run_id": run_id},
            path,
            compress=3,
        )
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        mlflow.log_param("model_sha256", digest)
        mlflow.log_artifact(str(path), artifact_path="model")
        path.replace(directory / path.name)
    return digest


def train(seed):
    manifest = json.loads((DATA / "manifest.json").read_bytes())
    if seed != manifest["seed"]:
        raise ValueError("Execute prepare_data com a mesma semente do treinamento.")
    training = read_split("train", manifest)
    validation = read_split("validation", manifest)
    baseline = evaluate(majority(training), validation)
    configure()
    with tracked("majoritaria", manifest, {"strategy": "most_frequent"}, baseline) as baseline_id:
        print("Referência:", baseline_id, baseline["f1_macro"])

    model, params, grid = select(training, validation, seed)
    scores = evaluate(model, validation)
    with tracked("tfidf-logistica", manifest, params, scores) as run_id:
        mlflow.set_tag("baseline_id", baseline_id)
        mlflow.log_dict({"candidates": grid}, "selection.json")
        check_candidate(scores, baseline)
        test = evaluate(model, read_split("test", manifest))
        log_scores("test", test)
        digest = export(model, params, run_id, Path(os.getenv("ARTIFACT_DIR", "artifacts")))
        print(
            json.dumps(
                {
                    "run_id": run_id,
                    "sha256": digest,
                    **params,
                    "accuracy": test["accuracy"],
                    "f1_macro": test["f1_macro"],
                    "recall_technical": test["recall_technical"],
                },
                indent=2,
            )
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    train(parser.parse_args().seed)
