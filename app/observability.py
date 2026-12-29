"""Eventos da API sem conteúdo do chamado ou parâmetros da URL."""

import json
import logging
from time import perf_counter
from uuid import uuid4

from fastapi import Request

logger = logging.getLogger("uvicorn.error.atendimento")


async def observe(request: Request, call_next):
    path = request.scope["path"]
    if request.method != "POST" or path not in {"/triagem", "/chat"}:
        return await call_next(request)

    start = perf_counter()
    identifier = uuid4().hex
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["X-Request-ID"] = identifier
        return response
    finally:
        bundle = request.app.state.bundle
        decision = {422: "invalido", 503: "indisponivel", 504: "tempo_esgotado"}.get(status, "erro")
        if status == 200:
            decision = getattr(request.state, "decision", "classificado")
        event = {
            "id": identifier,
            "rota": path,
            "http": status,
            "decisao": decision,
            "modelo_versao": bundle["run_id"] if bundle else None,
            "duracao_ms": round((perf_counter() - start) * 1000, 3),
        }
        logger.info(json.dumps(event, separators=(",", ":")))
