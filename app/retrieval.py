import re
import unicodedata

from app.chunks import Chunk

MIN_SCORE = 0.88
# Palavras comuns de atendimento não identificam um procedimento do manual.
GENERIC = set(
    "como onde devo qual para pelo minha tenho posso consigo fazer quero preciso "
    "configurar configuracao instalar instalacao conectar roteador archer ax12 "
    "wifi rede esse essa neste nesse este isso ajuda quando quais sobre usar "
    "primeiro primeira estou faco".split()
)


def topics(text: str) -> set[str]:
    folded = unicodedata.normalize("NFD", text.casefold()).encode("ascii", "ignore").decode()
    words = re.findall(r"[a-z0-9]{3,}", folded)
    # Flexões como reinício, reiniciar e reinicialização compartilham o prefixo.
    return {
        ("alter" if w[:5] in {"troca", "mudar", "alter"} else w[:6])
        for w in words
        if w not in GENERIC
        and (
            len(w) >= 4
            or w in {"led", "wan", "lan", "wps", "vpn", "dns", "qos", "mac", "nat", "pin", "usb"}
        )
    }


def physical_reset(terms: set[str]) -> bool:
    hardware = {"botao", "aperta", "aperto", "pressi", "segura"}
    return (
        "reset" in terms
        and bool(terms & hardware)
        and bool(terms & {"tempo", "segund", "fabric", "restau", "redefi"})
    )


def search_text(question: str) -> str:
    """Desambiguar perguntas curtas apenas para o encoder local."""
    terms = topics(question)
    if physical_reset(terms):
        return (
            f"{question} Botão WPS/Reset. Pressione e segure o botão por segundos "
            "para redefinir o roteador para as configurações de fábrica."
        )
    if terms == {"reinic"}:
        return f"{question} Reiniciar o modem e o roteador."
    if terms == {"alter", "senha"} and re.search(r"wi-?fi|sem fio", question, re.I):
        return f"{question} Alterar senha da rede sem fio (SSID)."
    return question


def rerank(question: str, hits: list[tuple[Chunk, float]]) -> list[tuple[Chunk, float]]:
    intent = topics(question)

    def relevance(hit):
        chunk, score = hit
        matched = intent & topics(chunk.text)
        return score + 0.07 * len(matched) / max(1, len(intent))

    return sorted(hits, key=relevance, reverse=True)[:3]


def eligible(question: str, hits: list[tuple[Chunk, float]]) -> list[Chunk]:
    intent = topics(question)
    candidates = [c for c, score in hits if score >= MIN_SCORE and intent & topics(c.text)]
    if physical_reset(intent):
        # O comando RESTORE do painel não descreve o tempo de pressão do botão.
        return [c for c in candidates if {"botao", "reset", "segund"} <= topics(c.text)][:1]
    if not candidates:
        return []
    # Se o primeiro trecho cobre menos da metade dos termos, oferecer uma alternativa.
    coverage = len(intent & topics(candidates[0].text)) / len(intent)
    return candidates[:2] if coverage < 0.5 else candidates[:1]
