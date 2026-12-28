import os
from pathlib import Path

from dotenv import load_dotenv

from app.embeddings import Encoder, verify
from app.index import Index, build
from app.source import fetch_manual


def main():
    load_dotenv(".env")
    directory = Path(os.getenv("ARTIFACT_DIR", "artifacts"))
    fetch_manual(directory)
    verify(directory / "e5", download=True)
    encoder = Encoder(directory / "e5")
    build(directory, encoder)
    index = Index(directory, encoder)
    total = len({c.pagina for c in index.chunks})
    print(f"{total} páginas · {index.db.ntotal} trechos · {index.manual_id}")


if __name__ == "__main__":
    main()
