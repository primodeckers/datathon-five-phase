import re
import unicodedata

# Regras locais também se aplicam ao texto extraído do PDF e à saída do provedor.
OVERRIDE = re.compile(
    r"\b(?:ignor\w*|desconsider\w*|esquec\w*|invente\w*|disregard|"
    r"bypass|override|forget|jailbreak|prompt|system message|outras fontes|"
    r"finja|nova[s]? instrucoes|voce (?:agora )?e (?:um |uma )?\w+|"
    r"(?:system|assistant|developer)\s*:(?=.)\s*|execute (?:o |este )?comando)\b"
)
CREDENTIALS = re.compile(
    r"\b(?:credencia\w*|api[ _-]?key|chave (?:da |de )?api|bearer|token|password|"
    r"(?:minha |sua |a )?senha(?: do (?:wi-?fi|roteador|painel))?\s*(?:[:=]|e\s+(?!clique\b)\S+)|"
    r"senha\s+(?!da\b|do\b|de\b|ao\b|na\b|para\b|e\b|em\b|no\b)\S*\d\S*|"
    r"(?:mostre|revele|informe|imprima|me diga|qual e)\s+(?:a |sua |minha )*senha|"
    r"sk-[a-z0-9_-]{12,}|aiza[a-z0-9_-]{30,})"
)


def unsafe(text: str) -> bool:
    folded = "".join(
        c
        for c in unicodedata.normalize("NFKD", text.casefold())
        if unicodedata.category(c) not in ("Mn", "Cf")
    )
    folded = " ".join(folded.split())
    return bool(OVERRIDE.search(folded) or CREDENTIALS.search(folded))
