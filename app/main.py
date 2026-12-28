import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path

import joblib
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, field_validator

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
        if not text:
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
    yield


app = FastAPI(title="Copiloto de suporte", lifespan=lifespan)


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Envie somente o campo texto com 1 a 1000 caracteres e conteúdo não vazio."
        },
    )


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


@app.get("/ready", summary="Verificar o classificador")
def ready(request: Request):
    return {"status": "ready", "modelo_versao": get_bundle(request)["run_id"]}


@app.post("/triagem", summary="Classificar um chamado")
def triagem(chamado: Chamado, request: Request) -> Triagem:
    return classify(chamado.texto, get_bundle(request))
