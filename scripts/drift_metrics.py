"""Uma configuração de drift para as duas comparações do experimento."""

import os

from scripts.signals import CATEGORY, NUMERIC

ALPHA = 0.05
SHARE = 0.5


def compare(reference, current):
    # O relatório local não depende dos serviços de telemetria do Evidently.
    os.environ["DO_NOT_TRACK"] = "1"
    os.environ["EVIDENTLY_DISABLE_TELEMETRY"] = "1"
    from evidently import DataDefinition, Dataset, Report
    from evidently.presets import DataDriftPreset

    def dataset(frame):
        if list(frame.columns) != [*NUMERIC, CATEGORY]:
            raise ValueError("Esquema de sinais inesperado.")
        definition = DataDefinition(numerical_columns=NUMERIC, categorical_columns=[CATEGORY])
        return Dataset.from_pandas(frame, definition)

    preset = DataDriftPreset(
        num_method="ks", cat_method="chisquare", threshold=ALPHA, drift_share=SHARE
    )
    snapshot = Report([preset], include_tests=True).run(dataset(current), dataset(reference))
    return snapshot, decisions(snapshot.dict())


def decisions(result):
    """Ler os testes do Evidently pelos IDs, sem depender da ordem dos gráficos."""
    status = {test["metric_config"]["metric_id"]: test["status"].value for test in result["tests"]}
    columns = {}
    total = None
    for metric in result["metrics"]:
        test = status[metric["id"]]
        if test not in {"SUCCESS", "FAIL"}:
            raise ValueError("Teste de drift inconclusivo.")
        config = metric["config"]
        if "column" in config:
            columns[config["column"]] = {
                "metodo": config["method"],
                "p": float(metric["value"]),
                "alerta": test == "FAIL",
            }
        else:
            total = {"sinais": int(metric["value"]["count"]), "alerta": test == "FAIL"}
    if total is None or set(columns) != set([*NUMERIC, CATEGORY]):
        raise ValueError("Resultado de drift incompleto.")
    if total["sinais"] != sum(c["alerta"] for c in columns.values()):
        raise ValueError("Decisões de drift inconsistentes.")
    return {**total, "colunas": columns}
