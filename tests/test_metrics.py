import pytest

from scripts.metrics import TECH, evaluate, majority
from scripts.source import LABELS


def test_majority_uses_train_distribution_only():
    model = majority((["a", "b", "c"], ["compra", "compra", TECH]))
    result = evaluate(model, (["x", "y", "z"], [TECH, TECH, "compra"]))
    assert result["accuracy"] == pytest.approx(1 / 3)
    assert result["f1_macro"] == pytest.approx(0.5 / len(LABELS))
    assert result["recall_technical"] == 0
    assert result["confusion_matrix"][LABELS.index(TECH)][LABELS.index("compra")] == 2
