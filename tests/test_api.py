from unittest.mock import Mock

import joblib
import pytest
from fastapi.testclient import TestClient
from sklearn.dummy import DummyClassifier

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    model = DummyClassifier(strategy="prior").fit(
        ["a", "b", "c"], ["suporte_tecnico", "compra", "suporte_tecnico"]
    )
    joblib.dump({"pipeline": model, "run_id": "abc", "threshold": 0.7}, tmp_path / "triagem.joblib")
    monkeypatch.setenv("ARTIFACT_DIR", str(tmp_path))
    with TestClient(app) as c:
        yield c


@pytest.fixture(params=["/triagem", "/chat"])
def route(request):
    return request.param


@pytest.mark.parametrize("text", ["x", "x" * 1000])
def test_low_confidence_does_not_route(client, text):
    response = client.post("/triagem", json={"texto": text})
    assert response.status_code == 200
    assert response.json() == {
        "categoria": "suporte_tecnico",
        "confianca": pytest.approx(2 / 3),
        "tecnico": False,
        "modelo_versao": "abc",
    }


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"texto": None},
        {"texto": 42},
        {"texto": ""},
        {"texto": "  "},
        {"texto": "x" * 1001},
        {"texto": "segredo", "campo": "segredo"},
    ],
)
def test_rejects_bad_input_without_echo(client, body, route):
    response = client.post(route, json=body)
    assert response.status_code == 422
    assert "segredo" not in response.text


def test_invalid_json(client, route):
    result = client.post(
        route, content=b'{"segredo":', headers={"Content-Type": "application/json"}
    )
    assert result.status_code == 422
    assert "segredo" not in result.text


def test_ready_identifies_model(client):
    response = client.get("/ready")
    assert response.status_code == 503
    assert response.json()["modelo_versao"] == "abc"
    assert not response.json()["indice"]


@pytest.mark.parametrize("corrupted", [True, False])
def test_process_survives_unavailable_model(monkeypatch, tmp_path, corrupted):
    monkeypatch.setenv("ARTIFACT_DIR", str(tmp_path))
    if corrupted:
        (tmp_path / "triagem.joblib").write_bytes(b"")
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/ready").status_code == 503
        assert client.post("/triagem", json={"texto": "olá"}).status_code == 503


@pytest.mark.parametrize("text", ["x", "x" * 1000])
def test_chat_low_confidence(client, text):
    assert client.post("/chat", json={"texto": text}).json()["status"] == "encaminhado"


@pytest.mark.parametrize(
    ("body", "reason"),
    [
        ({}, "obrigatório"),
        ({"texto": False}, "string"),
        ({"texto": "\u200b"}, "vazio"),
        ({"texto": " " * 1000 + "x"}, "1.000"),
        ({"texto": "x", "segredo": "não publicar"}, "somente"),
    ],
)
def test_invalid_request_stops_before_processing(client, route, body, reason):
    app.state.bundle["pipeline"] = Mock()
    app.state.index = Mock()
    app.state.provider = Mock()
    response = client.post(route, json=body)
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert "texto" in detail and reason in detail and "segredo" not in detail
    app.state.bundle["pipeline"].predict_proba.assert_not_called()
    app.state.index.search.assert_not_called()
    app.state.provider.assert_not_called()
