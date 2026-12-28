import os
import platform
import subprocess
from contextlib import contextmanager

import mlflow
import sklearn

EXPERIMENT = "triagem-suporte"


def configure():
    uri = os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
    mlflow.set_tracking_uri(uri)
    mlflow.set_experiment(EXPERIMENT)


def log_scores(split, result):
    metrics = {
        f"{split}_{key}": result[key] for key in ("accuracy", "f1_macro", "recall_technical")
    }
    metrics.update(
        {f"{split}_f1_{label}": values["f1-score"] for label, values in result["per_class"].items()}
    )
    mlflow.log_metrics(metrics)
    mlflow.log_dict(result, f"{split}.json")


@contextmanager
def tracked(name, manifest, params, validation):
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    with mlflow.start_run(run_name=name) as run:
        mlflow.log_params(
            {
                "seed": manifest["seed"],
                "dataset": manifest["revision"],
                "train_sha256": manifest["splits"]["train"]["sha256"],
                "git_commit": commit,
                "python": platform.python_version(),
                "sklearn": sklearn.__version__,
                **params,
            }
        )
        mlflow.log_dict(manifest, "manifest.json")
        log_scores("validation", validation)
        yield run.info.run_id
