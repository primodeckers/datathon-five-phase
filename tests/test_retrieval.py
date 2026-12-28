from app.chunks import Chunk
from app.retrieval import eligible


def test_reject_generic_matches_and_weak_evidence():
    c = Chunk("v1", 1, "Como reiniciar o roteador", "a")
    assert not eligible("Configurar telefonia no roteador", [(c, 0.96)])
    assert not eligible("Reinício", [(c, 0.82)])
    assert eligible("Reinício", [(c, 0.91)]) == [c]


def test_manual_features_and_generic_words():
    c = Chunk("v1", 41, "Configurar rede de convidados.", "a")
    assert eligible("Como ativar o Wi-Fi para convidados?", [(c, 0.88)]) == [c]
    assert not eligible("Como configurar a rede?", [(c, 0.99)])
    assert not eligible("Rede de convidados", [(c, 0.879)])


def test_only_best_eligible_passage_is_sent():
    a = Chunk("v", 1, "Apresentação geral.", "a")
    b = Chunk("v", 2, "Porta WAN.", "b")
    c = Chunk("v", 3, "Conexão WAN.", "c")
    assert eligible("Onde conectar na WAN?", [(a, 0.95), (b, 0.93), (c, 0.91)]) == [b]
