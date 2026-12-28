import hashlib
import json
import os
from pathlib import Path

import joblib
import mlflow
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.text import group_key
from scripts.metrics import evaluate
from scripts.prepare_data import DATA, read_split

pytestmark = pytest.mark.integration


def test_public_splits_have_no_overlap():
    manifest = json.loads((DATA / "manifest.json").read_bytes())
    keys = []
    for split in ("train", "validation", "test"):
        texts, _ = read_split(split, manifest)
        keys.extend(group_key(t) for t in texts)
    assert len(set(keys)) == len(keys)
    assert (
        len(keys)
        == manifest["rows"] - sum(manifest["rejected"].values()) + manifest["domain_train_only"]
    )


def test_mlflow_model_matches_api(tmp_path):
    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000"))
    local = Path(os.getenv("ARTIFACT_DIR", "artifacts")) / "triagem.joblib"
    with TestClient(app) as client:
        run_id = client.get("/ready").json()["modelo_versao"]
        run = mlflow.get_run(run_id)
        baseline = mlflow.get_run(run.data.tags["baseline_id"])
        assert run.info.status == baseline.info.status == "FINISHED"
        assert run.data.params["train_sha256"] == baseline.data.params["train_sha256"]
        assert (
            run.data.metrics["validation_f1_macro"] > baseline.data.metrics["validation_f1_macro"]
        )
        assert run.data.metrics["validation_recall_technical"] > 0
        downloaded = mlflow.artifacts.download_artifacts(
            run_id=run_id, artifact_path="model/triagem.joblib", dst_path=str(tmp_path)
        )
        assert Path(downloaded).read_bytes() == local.read_bytes()
        assert hashlib.sha256(local.read_bytes()).hexdigest() == run.data.params["model_sha256"]
        model = joblib.load(downloaded)["pipeline"]
        manifest = json.loads((DATA / "manifest.json").read_bytes())
        split = read_split("test", manifest)
        metrics = evaluate(model, split)
        for name in ("accuracy", "f1_macro", "recall_technical"):
            assert metrics[name] == pytest.approx(run.data.metrics[f"test_{name}"], abs=0.001)
        for text, expected in zip(split[0], model.predict(split[0]), strict=True):
            response = client.post("/triagem", json={"texto": text})
            assert response.status_code == 200
            assert response.json()["categoria"] == expected
            assert response.json()["modelo_versao"] == run_id
