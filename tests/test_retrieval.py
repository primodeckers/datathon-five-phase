from app.chunks import Chunk
from app.retrieval import eligible


def test_reject_generic_matches_and_weak_evidence():
    c = Chunk("v1", 1, "Como reiniciar o roteador", "a")
    assert not eligible("Configurar telefonia no roteador", [(c, 0.96)])
    assert not eligible("Reinício", [(c, 0.82)])
    assert eligible("Reinício", [(c, 0.91)]) == [c]
