from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

from scripts.source import LABELS

TECH = "suporte_tecnico"


def majority(train):
    return DummyClassifier(strategy="most_frequent").fit(*train)


def evaluate(model, split):
    texts, labels = split
    predictions = model.predict(texts)
    report = classification_report(
        labels, predictions, labels=LABELS, output_dict=True, zero_division=0
    )
    return {
        "accuracy": accuracy_score(labels, predictions),
        "f1_macro": report["macro avg"]["f1-score"],
        "recall_technical": report[TECH]["recall"],
        "per_class": {label: report[label] for label in LABELS},
        "labels": LABELS,
        "confusion_matrix": confusion_matrix(labels, predictions, labels=LABELS).tolist(),
    }
