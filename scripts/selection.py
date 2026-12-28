from itertools import product

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.pipeline import Pipeline
from threadpoolctl import threadpool_limits

from scripts.metrics import TECH, evaluate


def select_threshold(model, validation):
    texts, labels = validation
    probabilities = model.predict_proba(texts)
    category = model.classes_[probabilities.argmax(axis=1)]
    technical = np.asarray(labels) == TECH

    def score(threshold):
        routed = (category == TECH) & (probabilities.max(axis=1) >= threshold)
        return f1_score(technical, routed, zero_division=0)

    # Em empate, preservar a cobertura de chamados técnicos.
    return max((0.20, 0.30, 0.40, 0.50, 0.60, 0.70), key=score)


def select(train, validation, seed):
    candidates = []
    best = None
    with threadpool_limits(limits=1):
        for (analyzer, ngrams), strength in product(
            [("word", (1, 2)), ("char_wb", (3, 5))], [1.0, 5.0, 20.0]
        ):
            model = Pipeline(
                [
                    (
                        "tfidf",
                        TfidfVectorizer(
                            strip_accents="unicode",
                            analyzer=analyzer,
                            ngram_range=ngrams,
                            sublinear_tf=True,
                        ),
                    ),
                    ("classifier", LogisticRegression(C=strength, random_state=seed, max_iter=500)),
                ]
            ).fit(*train)
            metrics = evaluate(model, validation)
            params = {"analyzer": analyzer, "ngrams": str(ngrams), "C": strength}
            candidates.append(
                {
                    **params,
                    **{key: metrics[key] for key in ("accuracy", "f1_macro", "recall_technical")},
                }
            )
            rank = (metrics["f1_macro"], metrics["recall_technical"])
            if best is None or rank > best[0]:
                best = rank, model, params
    _, model, params = best
    params["threshold"] = select_threshold(model, validation)
    return model, params, candidates
