import hashlib
import re
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError

MANUAL = Path("docs/manual/brisa-r1.pdf")


@dataclass(frozen=True)
class Page:
    manual_id: str
    pagina: int
    text: str


def pages(path: Path = MANUAL) -> list[Page]:
    raw = path.read_bytes()
    version = hashlib.sha256(raw).hexdigest()
    result = []
    try:
        reader = PdfReader(BytesIO(raw), strict=True)
        for n, page in enumerate(reader.pages, 1):
            lines = page.extract_text().splitlines()
            if len(lines) >= 3 and " ".join(lines[0].split()) == "BRISA R1 / GUIA DO ROTEADOR":
                # Marcar o fim do título para validar frases completas na resposta.
                lines = [lines[1] + ".", *lines[2:]]
            text = " ".join(" ".join(lines).split())
            text = re.sub(r" COPILOTO DE SUPORTE / MODELO FICTÍCIO / V1 \d+ / \d+$", "", text)
            if not text:
                raise ValueError(f"Página {n} sem texto")
            result.append(Page(version, n, text))
    except PdfReadError:
        raise ValueError("PDF inválido") from None
    if not result:
        raise ValueError("Manual vazio")
    return result
