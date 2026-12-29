from app.chunks import Chunk
from app.retrieval import eligible, rerank, search_text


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


def test_specific_terms_outweigh_a_small_semantic_gap():
    broad = Chunk("v", 2, "Salvar as configurações do roteador.", "x")
    exact = Chunk("v", 3, "Alterar configurações de DNS e DHCP.", "y")
    hits = rerank("Trocar configurações de DNS e DHCP", [(broad, 0.91), (exact, 0.89)])
    assert hits == [(exact, 0.89), (broad, 0.91)]
    assert eligible("Trocar configurações de DNS e DHCP", hits) == [exact]


def test_ambiguous_match_offers_at_most_one_alternative():
    a = Chunk("v", 1, "Internet por cabo.", "a")
    b = Chunk("v", 2, "Interferência de outras redes.", "b")
    c = Chunk("v", 3, "Interferência eletromagnética.", "c")
    hits = [(a, 0.96), (b, 0.92), (c, 0.91)]
    assert eligible("Interferência causada por equipamentos", hits) == [b, c]


def test_only_short_unambiguous_queries_are_expanded():
    assert "modem" in search_text("Como reiniciar o roteador?")
    assert "SSID" in search_text("Quero trocar a senha do Wi-Fi")
    for q in ["Agendar reinício do roteador", "Mudar a senha do painel", "Reset de fábrica"]:
        assert search_text(q) == q


def test_reset_requires_evidence_about_the_physical_button():
    q = "Por quantos segundos devo segurar o botão de reset do roteador?"
    expanded = search_text(q)
    assert "WPS/Reset" in expanded and "6" not in expanded
    panel = Chunk("v", 83, "Clique em RESTORE para restaurar as configurações de fábrica.", "a")
    button = Chunk("v", 9, "Botão WPS/Reset. Pressione por alguns segundos.", "b")
    assert eligible(q, [(panel, 0.96), (button, 0.91)]) == [button]
    assert not eligible(q, [(panel, 0.96), (button, 0.87)])
    for other in [
        "Como reiniciar o roteador?",
        "Como usar o botão WPS?",
        "Reset de fábrica no painel",
        "Quanto tempo demora o reset da senha?",
    ]:
        assert "WPS/Reset" not in search_text(other)
