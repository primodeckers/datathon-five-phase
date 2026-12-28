import hashlib

import joblib
import pytest

from scripts import train
from scripts.metrics import majority


@pytest.mark.parametrize("f1,recall", [(0.1, 0.5), (0.9, 0)])
def test_validation_gate(f1, recall):
    with pytest.raises(ValueError, match="insuficiente"):
        train.check_candidate({"f1_macro": f1, "recall_technical": recall}, {"f1_macro": 0.1})


def test_export_is_the_exact_artifact_logged(tmp_path, monkeypatch):
    params = {}
    monkeypatch.setattr(train.mlflow, "log_param", params.__setitem__)

    def capture(path, artifact_path):
        assert artifact_path == "model"
        assert hashlib.sha256(train.Path(path).read_bytes()).hexdigest() == params["model_sha256"]

    monkeypatch.setattr(train.mlflow, "log_artifact", capture)
    model = majority((["a", "b", "c"], ["compra", "compra", "outros"]))
    digest = train.export(model, {"threshold": 0.4}, "run-id", tmp_path)
    path = tmp_path / "triagem.joblib"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    bundle = joblib.load(path)
    assert bundle["pipeline"].predict(["teste"]).tolist() == ["compra"]
    assert (bundle["run_id"], bundle["threshold"]) == ("run-id", 0.4)
