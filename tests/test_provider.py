import json

import httpx
import pytest

from app.provider import Provider, TimedOut, Unavailable, configured


@pytest.mark.parametrize("name", ["gemini", "ollama"])
def test_provider_contract(name, caplog):
    payload = {"pergunta": "teste", "trechos": []}

    def handler(req):
        assert req.extensions["timeout"]["read"] == (90 if name == "ollama" else 45)
        body = json.loads(req.content)
        assert "Archer AX12 V1" in req.content.decode()
        assert "secret" not in str(req.url) and "secret" not in req.content.decode()
        if name == "gemini":
            assert req.headers["x-goog-api-key"] == "secret"
            assert req.url.path == "/v1beta/models/m:generateContent"
            schema = body["generationConfig"]["responseJsonSchema"]
            assert schema["properties"]["trecho_ids"]["maxItems"] == 1
            assert set(schema["required"]) == {"resposta", "trecho_ids"}
            assert json.loads(body["contents"][0]["parts"][0]["text"]) == payload
            return httpx.Response(
                200, json={"candidates": [{"content": {"parts": [{"text": "{}"}]}}]}
            )
        assert req.url.host == "127.0.0.1" and "x-goog-api-key" not in req.headers
        assert json.loads(body["messages"][1]["content"]) == payload
        return httpx.Response(200, json={"message": {"content": "{}"}})

    assert Provider(name, "m", "secret", httpx.MockTransport(handler))(payload) == "{}"
    assert "secret" not in caplog.text


@pytest.mark.parametrize("status", [429, 500, 200, None])
def test_provider_errors(status):
    def handler(req):
        if status is None:
            raise httpx.ReadTimeout("secret")
        return httpx.Response(status, json={"detail": "secret"})

    with pytest.raises(TimedOut if status is None else Unavailable) as error:
        Provider("gemini", "m", "secret", httpx.MockTransport(handler))({})
    assert "secret" not in str(error.value)


def test_config_requires_explicit_provider(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("LLM_MODEL", "model")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert configured() is None
    monkeypatch.setenv("GEMINI_API_KEY", "secret")
    assert configured().name == "gemini"
    monkeypatch.setenv("LLM_MODEL", "bad?key")
    assert configured() is None


def test_ollama_reaches_desktop_host(monkeypatch):
    monkeypatch.setenv("OLLAMA_VIA_DOCKER", "1")

    def handler(req):
        assert str(req.url) == "http://host.docker.internal:11434/api/chat"
        assert "x-goog-api-key" not in req.headers
        return httpx.Response(200, json={"message": {"content": "{}"}})

    assert Provider("ollama", "m", transport=httpx.MockTransport(handler))({}) == "{}"


@pytest.mark.parametrize("finish", ["MAX_TOKENS", "SAFETY", "RECITATION"])
def test_gemini_rejects_interrupted_generation(finish):
    candidate = {"finishReason": finish, "content": {"parts": [{"text": "{}"}]}}
    transport = httpx.MockTransport(lambda _: httpx.Response(200, json={"candidates": [candidate]}))
    with pytest.raises(Unavailable):
        Provider("gemini", "m", "secret", transport)({})


def test_gemini_joins_only_answer_parts():
    parts = [{"thought": True, "text": "interno"}, {"text": "{"}, {"text": "}"}]
    candidate = {"finishReason": "STOP", "content": {"parts": parts}}
    transport = httpx.MockTransport(lambda _: httpx.Response(200, json={"candidates": [candidate]}))
    assert Provider("gemini", "m", "secret", transport)({}) == "{}"
