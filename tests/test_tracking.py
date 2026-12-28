from scripts import tracking


def test_logged_metrics_are_named_by_split(monkeypatch):
    logged = {}
    files = {}
    monkeypatch.setattr(tracking.mlflow, "log_metrics", logged.update)
    monkeypatch.setattr(tracking.mlflow, "log_dict", lambda obj, name: files.update({name: obj}))
    result = {
        "accuracy": 0.7,
        "f1_macro": 0.6,
        "recall_technical": 0.8,
        "per_class": {"compra": {"f1-score": 0.55}},
    }
    tracking.log_scores("validation", result)
    assert logged["validation_accuracy"] == 0.7
    assert logged["validation_f1_compra"] == 0.55
    assert files["validation.json"] == result
