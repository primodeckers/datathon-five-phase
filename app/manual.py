import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from pypdf.errors import PdfReadError

from app.source import verify_pdf


@dataclass(frozen=True)
class Page:
    manual_id: str
    pagina: int
    text: str


def support_text(number: int, raw: str) -> str:
    """Capítulos e FAQ da edição 1910013387. A referência é a página física do PDF."""
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    if number < 96:
        # As aberturas de capítulo não têm número impresso abaixo do cabeçalho.
        if len(lines) < 2 or not lines[1].isdigit():
            return ""
        lines = lines[2:]
    elif lines and lines[0].isdigit():
        lines = lines[1:]
    body = []
    for i, line in enumerate(lines):
        if re.match(r"^\d{1,2}\.\s*\d{1,2}\.\s+", line):
            body.append("\n")
            # Um título longo pode terminar em uma palavra isolada na linha seguinte.
            if i + 1 < len(lines) and lines[i + 1].isalpha():
                line += " " + lines[i + 1]
                lines[i + 1] = ""
            if not line.endswith((".", ":", "?")):
                line += "."
        if line.startswith("• Para "):
            body.append("\n")
        # Remover marcadores de lista sem alterar durações, endereços ou valores.
        line = re.sub(r"^(?:•\s*|(?:\d{1,2}\.\s+)+|\d{1,2}\s*\)\s+)", "", line)
        body.append(line)
    sections = " ".join(body).split("\n")
    return "\n".join(" ".join(s.split()) for s in sections if s.strip()).replace("Wi- Fi", "Wi-Fi")


def pages(path: Path, *, official: bool = True) -> list[Page]:
    raw = path.read_bytes()
    if official:
        verify_pdf(raw)
    version = hashlib.sha256(raw).hexdigest()
    result = []
    try:
        loader = PyPDFLoader(str(path), mode="page", extract_images=False)
        for document in loader.lazy_load():
            # Metadados do LangChain começam em zero. A fonte usa a página física.
            n = document.metadata["page"] + 1
            if official and not 7 <= n <= 104:
                continue
            text = document.page_content
            if official:
                text = support_text(n, text)
                if not text:
                    continue
            else:
                text = " ".join(text.split())
            if not text:
                raise ValueError(f"Página {n} sem texto")
            result.append(Page(version, n, text))
    except PdfReadError:
        raise ValueError("PDF inválido") from None
    if path.read_bytes() != raw:
        raise ValueError("PDF alterado durante a leitura")
    if not result:
        raise ValueError("Manual vazio")
    return result
