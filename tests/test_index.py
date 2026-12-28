import numpy as np
import pytest
from reportlab.pdfgen.canvas import Canvas

from app.index import Index, build


class FakeEncoder:
    def encode(self, texts, *, query):
        matrix = np.eye(len(texts), 384, dtype="float32")
        return matrix[:, ::-1].copy() if query else matrix


def test_manifest_guards_faiss(tmp_path):
    encoder = FakeEncoder()
    build(tmp_path, encoder)
    index = Index(tmp_path, encoder)
    assert index.db.ntotal == 8
    assert len(index.search("teste")) == 3
    other = tmp_path / "changed.pdf"
    pdf = Canvas(str(other))
    pdf.drawString(20, 30, "Outra versão")
    pdf.save()
    with pytest.raises(ValueError, match="incompatível"):
        Index(tmp_path, encoder, other)
    (tmp_path / "manual.npy").write_bytes(b"broken")
    with pytest.raises(ValueError, match="incompatível"):
        Index(tmp_path, encoder)
