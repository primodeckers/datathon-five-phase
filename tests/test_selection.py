from scripts.metrics import TECH
from scripts.selection import select


def test_selection_does_not_fit_validation_words():
    train = (
        ["erro erro", "falha erro", "cancelar", "cancelar conta"],
        [TECH, TECH, "cancelamento", "cancelamento"],
    )
    validation = (["erro zzzzzzz", "cancelar"], [TECH, "cancelamento"])
    model, params, results = select(train, validation, 42)
    assert len(results) == 6
    assert not any("zzz" in term for term in model["tfidf"].vocabulary_)
    assert model.predict(validation[0]).tolist() == validation[1]
    assert params["threshold"] == 0.20
