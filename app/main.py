import logging
import os
import unicodedata
from contextlib import asynccontextmanager
from pathlib import Path

import joblib
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.answer import Chat, stop, validate
from app.context import Blocked, generate
from app.embeddings import Encoder
from app.guards import unsafe
from app.index import Index
from app.observability import observe
from app.provider import TimedOut, Unavailable, configured
from app.retrieval import eligible
from app.text import clean_text


class Chamado(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {"texto": "Como reiniciar o roteador?"},
                {"texto": "Quero cancelar meu plano de internet."},
            ]
        },
    )
    texto: str = Field(strict=True, min_length=1, max_length=1000)

    @field_validator("texto")
    @classmethod
    def normalizar(cls, value: str) -> str:
        text = clean_text(value)
        if not any(not unicodedata.category(c).startswith("C") and not c.isspace() for c in text):
            raise ValueError("Texto vazio")
        return text


class Triagem(BaseModel):
    categoria: str
    confianca: float = Field(ge=0, le=1)
    tecnico: bool = Field(
        description="Categoria técnica com confiança suficiente para consultar o manual."
    )
    modelo_versao: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_dotenv(".env")
    path = Path(os.getenv("ARTIFACT_DIR", "artifacts")) / "triagem.joblib"
    # Carregar apenas o artefato local gerado pelo treino de confiança.
    app.state.bundle = None
    if path.is_file():
        try:
            bundle = joblib.load(path)
            classify("teste de disponibilidade", bundle)
            app.state.bundle = bundle
        except Exception:
            logging.getLogger(__name__).error("Não foi possível validar o classificador local.")
    app.state.provider = configured()
    app.state.index = None
    try:
        app.state.index = Index(path.parent, Encoder(path.parent / "e5"))
    except Exception:
        logging.getLogger(__name__).error("Índice indisponível. Execute scripts.build_index.")
    yield


app = FastAPI(title="Copiloto de suporte", lifespan=lifespan)
app.middleware("http")(observe)


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError):
    # As mensagens do validador podem incluir o corpo ou nomes enviados pelo cliente.
    reasons = {
        "missing": "O campo texto é obrigatório.",
        "string_type": "O campo texto deve ser uma string.",
        "string_too_long": "O campo texto aceita até 1.000 caracteres.",
        "string_too_short": "O campo texto não pode ser vazio.",
        "value_error": "O campo texto não pode ser vazio.",
        "extra_forbidden": "Envie somente o campo texto.",
    }
    reason = reasons.get(exc.errors()[0]["type"], "Envie um JSON válido com o campo texto.")
    return JSONResponse(status_code=422, content={"detail": reason})


def classify(text: str, bundle: dict) -> Triagem:
    model = bundle["pipeline"]
    probabilities = model.predict_proba([text])[0]
    index = probabilities.argmax()
    category = model.classes_[index]
    confidence = float(probabilities[index])
    return Triagem(
        categoria=category,
        confianca=confidence,
        tecnico=category == "suporte_tecnico" and confidence >= bundle["threshold"],
        modelo_versao=bundle["run_id"],
    )


def get_bundle(request: Request) -> dict:
    if request.app.state.bundle is None:
        raise HTTPException(503, "Classificador indisponível")
    return request.app.state.bundle


@app.get("/health", summary="Verificar o processo")
def health():
    return {"status": "ok"}


@app.get("/ready", summary="Verificar o modelo, o índice e a configuração do gerador")
def ready(request: Request):
    state = request.app.state
    checks = {
        "classificador": state.bundle is not None,
        "indice": state.index is not None,
        "provedor_configurado": state.provider is not None,
    }
    ok = all(checks.values())
    return JSONResponse(
        status_code=200 if ok else 503,
        content={
            "status": "ready" if ok else "unavailable",
            "modelo_versao": state.bundle["run_id"] if state.bundle else None,
            **checks,
        },
    )


@app.post("/triagem", summary="Classificar um chamado")
def triagem(chamado: Chamado, request: Request) -> Triagem:
    return classify(chamado.texto, get_bundle(request))


@app.post("/chat", summary="Consultar o manual do roteador")
def chat(chamado: Chamado, request: Request) -> Chat:
    answer = answer_chat(chamado.texto, request)
    request.state.decision = answer.status
    return answer


def answer_chat(text: str, request: Request) -> Chat:
    if unsafe(text):
        return stop("bloqueado")
    result = classify(text, get_bundle(request))
    category = result.categoria
    if not result.tecnico:
        return stop("encaminhado", category)
    state = request.app.state
    if state.index is None:
        raise HTTPException(503, "Índice indisponível")
    try:
        hits = state.index.search(text)
    except Exception:
        raise HTTPException(503, "Falha na busca") from None
    chunks = eligible(text, hits)
    if not chunks:
        return stop("sem_evidencia", category)
    if state.provider is None:
        raise HTTPException(503, "Gerador indisponível")
    try:
        raw, evidence = generate(state.provider, text, chunks)
    except Blocked:
        return stop("bloqueado", category)
    except TimedOut:
        raise HTTPException(504, "Tempo de geração esgotado") from None
    except Unavailable:
        raise HTTPException(503, "Gerador indisponível") from None
    return validate(raw, evidence, category)
