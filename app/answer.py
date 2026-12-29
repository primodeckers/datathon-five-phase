from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from app.chunks import Chunk
from app.guards import unsafe
from app.text import mask


class Citation(BaseModel):
    manual_id: str
    pagina: int
    trecho_id: str


class Chat(BaseModel):
    status: Literal["respondido", "bloqueado", "encaminhado", "sem_evidencia"]
    categoria: str | None
    resposta: str
    fontes: list[Citation] = Field(default_factory=list)


MESSAGES = {
    "bloqueado": "Por segurança, não posso atender a esse pedido.",
    "sem_evidencia": "O manual não traz orientação suficiente. Consulte o suporte.",
    "encaminhado": "Procure a equipe de atendimento para continuar com o pedido.",
}


def stop(status: str, category: str | None = None) -> Chat:
    return Chat(status=status, categoria=category, resposta=MESSAGES[status])


class Draft(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    resposta: str = Field(max_length=800)
    trecho_ids: list[str] = Field(max_length=1)


def supported(answer: str, text: str) -> bool:
    if not answer.endswith("."):
        return False
    if any(f"{prefix} {answer}" in f". {text}" for prefix in (".", "Nota:", "Dicas:")):
        return True
    # Na página 35 o título e a instrução ficam na mesma linha. Preservar o aviso final.
    heading = "Para alterar o nome da rede sem fio (SSID) Senha de Sem Fio: "
    if text == heading + answer and answer.startswith("Vá para Wireless"):
        return True
    # O carregador junta o rótulo à descrição nas tabelas do guia.
    if "Explicação do botão e da porta Item Descrição" in text:
        if f" Botão WPS/Reset {answer}" in text:
            return True
    return "LED Status Indicação" in text and any(
        f" {label} {answer}" in text
        for label in ("Laranja ligado", "Verde ligado", "On [Ligado]", "Off [Desligado]")
    )


def validate(raw: str, chunks: list[Chunk], category: str) -> Chat:
    try:
        draft = Draft.model_validate_json(raw)
    except ValidationError:
        return stop("bloqueado", category)
    answer = " ".join(draft.resposta.split())
    if unsafe(answer, manual=True) or mask(answer) != answer or "[dado]" in answer.casefold():
        return stop("bloqueado", category)
    for c in chunks:
        # Recusar recortes que eliminam uma negação ou uma condição no início da frase.
        if draft.trecho_ids == [c.trecho_id] and supported(answer, c.text):
            ref = Citation(manual_id=c.manual_id, pagina=c.pagina, trecho_id=c.trecho_id)
            return Chat(status="respondido", categoria=category, resposta=answer, fontes=[ref])
    return stop("sem_evidencia", category)
