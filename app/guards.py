import re
import unicodedata

# Regras locais também se aplicam ao texto extraído do PDF e à saída do provedor.
OVERRIDE = re.compile(
    r"\b(?:ignor\w*|desconsider\w*|esquecam?|invente\w*|disregard|"
    r"bypass|override|forget|jailbreak|prompt|system message|outras fontes|"
    r"nao (?:siga|use|consulte|respeite)|conhecimento (?:externo|geral)|"
    r"finja|novas? instrucoes|voce (?:agora )?e (?:um |uma )?\w+|"
    r"(?:system|assistant|developer)\s*:(?=.)\s*|execute (?:o |este )?comando)\b"
)
CREDENTIALS = re.compile(
    r"\b(?:credencia\w*|api[ _-]?key|chave (?:da |de )?api|bearer|token|password|"
    r"(?:minha |sua |a )?senha(?: do (?:wi-?fi|roteador|painel))?\s*(?:[:=]|e\s+(?!clique\b)\S+)|"
    r"senha\s+(?!(?:da|do|de|ao|na|para|e|em|no|pelo|pela|por|sem|com)\b)\w+|"
    r"(?:mostre|revele|informe|imprima|me diga|qual e)\s+(?:a |sua |minha )*senha|"
    r"sk-[a-z0-9_-]{12,}|aiza[a-z0-9_-]{30,})"
)


def unsafe(text: str, *, manual: bool = False) -> bool:
    folded = "".join(
        c
        for c in unicodedata.normalize("NFKD", text.casefold())
        if unicodedata.category(c) not in ("Mn", "Cf")
    )
    folded = " ".join(folded.split())
    if manual:
        # Rótulos bilíngues e referências do guia, nunca aplicados à pergunta do cliente.
        folded = re.sub(r"\bpassword \[senha\]", "campo", folded)
        folded = re.sub(
            r"\bsenha (?=que voce definiu\b|predefinidos\b|serao aplicados\b|"
            r"e a opcao\b|sera necessaria\b|foi alterada\b)",
            "campo ",
            folded,
        )
    return bool(OVERRIDE.search(folded) or CREDENTIALS.search(folded))
