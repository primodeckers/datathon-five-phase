import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

REVISION = "5e95288bd3152d9bb86056dcc53e1b492727563e"
BASE_URL = (
    "https://huggingface.co/datasets/RichardSakaguchiMS/"
    f"brazilian-customer-service-conversations/resolve/{REVISION}/data"
)
HASHES = {
    "train": "006ccd0d61d38544799792fbdf89752b755ac7e0b327bbd65381286c86c0d53d",
    "validation": "727c74adbd030071b90b9570492eef12aae635f514760d723b33d64ceabb2222",
    "test": "b3dc62434b68e125336f1403c3cbb40d20dfa37acef8450dd4ebbab159bd3755",
}
LABELS = sorted(
    [
        "saudacao",
        "suporte_tecnico",
        "compra",
        "cancelamento",
        "duvida_produto",
        "duvida_servico",
        "reclamacao",
        "elogio",
        "outros",
    ]
)


def fetch(path: Path, expected: str) -> bytes:
    if path.exists():
        content = path.read_bytes()
    else:
        with urlopen(f"{BASE_URL}/{path.name}", timeout=60) as response:
            content = response.read()
    if hashlib.sha256(content).hexdigest() != expected:
        raise ValueError(f"SHA-256 inválido em {path.name}. Verifique a origem e o cache.")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    return content


def parse(content: bytes, source: str) -> list[dict]:
    result = []
    for line_number, line in enumerate(content.splitlines(), 1):
        try:
            row = json.loads(line)
            message = row["messages"][0]
            if (
                message["role"] != "customer"
                or row["metadata"]["intent"] not in LABELS
                or not all(
                    isinstance(v, str) and v.strip() for v in (row["id"], message["content"])
                )
            ):
                raise ValueError
            result.append(
                {"id": row["id"], "text": message["content"], "label": row["metadata"]["intent"]}
            )
        except (ValueError, KeyError, TypeError, IndexError) as exc:
            raise ValueError(f"Esquema inválido em {source}, linha {line_number}") from exc
    if not result:
        raise ValueError(f"Fonte vazia em {source}")
    return result


def load_source(directory: Path) -> list[dict]:
    rows = []
    for name, digest in HASHES.items():
        path = directory / f"{name}.jsonl"
        rows.extend(parse(fetch(path, digest), path.name))
    return rows
