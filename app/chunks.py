from dataclasses import dataclass

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.manual import Page

SIZE = 800
OVERLAP = 120


@dataclass(frozen=True)
class Chunk(Page):
    trecho_id: str


def split(pages: list[Page]) -> list[Chunk]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=SIZE,
        chunk_overlap=OVERLAP,
        separators=["\n", r"(?<=[.!?]) ", " ", ""],
        is_separator_regex=True,
    )
    return [
        Chunk(p.manual_id, p.pagina, text, f"{p.manual_id[:12]}-p{p.pagina}-t{i}")
        for p in pages
        for i, text in enumerate(splitter.split_text(p.text), 1)
    ]
