"""Fonte oficial do guia em português. A API só usa a cópia local verificada."""

import hashlib
from pathlib import Path
from urllib.request import urlopen

URL = (
    "https://static.tp-link.com/upload/manual/2023/202308/20230807/"
    "1910013387_Archer%20AX12%28EU_US%291.0_UG_V1_PT.pdf"
)
SHA256 = "20c93199620aef5ab613d8aa9e666418e0476ac5d81785b887d256f522214540"
FILENAME = "archer-ax12-v1-pt.pdf"


def verify_pdf(raw: bytes):
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Guia do Archer AX12 incompatível com a edição 1910013387")


def fetch_manual(directory: Path) -> Path:
    path = directory / FILENAME
    if path.exists():
        verify_pdf(path.read_bytes())
        return path
    with urlopen(URL, timeout=60) as response:
        raw = response.read(4_000_000)
    verify_pdf(raw)
    directory.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".part")
    temp.write_bytes(raw)
    temp.replace(path)
    return path
