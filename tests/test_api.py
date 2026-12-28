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
def test_rejects_bad_input_without_echo(client, body):
    response = client.post("/triagem", json=body)
    assert response.status_code == 422
    assert "segredo" not in response.text


def test_invalid_json(client):
    result = client.post(
        "/triagem", content=b'{"segredo":', headers={"Content-Type": "application/json"}
    )
    assert result.status_code == 422
    assert "segredo" not in result.text
