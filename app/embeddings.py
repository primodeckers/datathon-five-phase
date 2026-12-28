import hashlib
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import onnxruntime as ort
from tokenizers import Padding, Tokenizer, Truncation

MODEL = "Xenova/multilingual-e5-small"
REV = "761b726dd34fb83930e26aab4e9ac3899aa1fa78"
FILES = {
    "tokenizer.json": "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39",
    "onnx/model_quantized.onnx": "f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193",
}


def verify(directory: Path, *, download=False):
    for name, expected in FILES.items():
        target = directory / Path(name).name
        if download and not target.exists():
            directory.mkdir(parents=True, exist_ok=True)
            url = f"https://huggingface.co/{MODEL}/resolve/{REV}/{name}"
            partial = target.with_suffix(".part")
            with urlopen(url, timeout=90) as response, partial.open("wb") as dest:
                while block := response.read(1024 * 1024):
                    dest.write(block)
            if checksum(partial) != expected:
                raise ValueError("Falha na verificação do download")
            partial.replace(target)
        if checksum(target) != expected:
            raise ValueError("Arquivo do E5 incompatível")


def checksum(path: Path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def pool(hidden, mask):
    vectors = (hidden * mask[:, :, None]).sum(axis=1) / mask.sum(axis=1, keepdims=True)
    return (vectors / np.linalg.norm(vectors, axis=1, keepdims=True)).astype("float32")


class Encoder:
    def __init__(self, directory: Path):
        verify(directory)
        tokenizer = Tokenizer.from_file(str(directory / "tokenizer.json"))
        tokenizer.padding = Padding(pad_id=1, pad_token="<pad>")
        tokenizer.truncation = Truncation(max_length=512)
        self.tokenizer = tokenizer.compile()
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        self.session = ort.InferenceSession(
            str(directory / "model_quantized.onnx"), options, providers=["CPUExecutionProvider"]
        )

    def encode(self, texts: list[str], *, query: bool):
        prefix = "query: " if query else "passage: "
        tokens = self.tokenizer.encode_batch([prefix + t for t in texts])
        ids = np.array([t.ids for t in tokens], dtype=np.int64)
        mask = np.array([t.attention_mask for t in tokens], dtype=np.int64)
        hidden = self.session.run(
            None, {"input_ids": ids, "attention_mask": mask, "token_type_ids": np.zeros_like(ids)}
        )[0]
        return pool(hidden, mask)
