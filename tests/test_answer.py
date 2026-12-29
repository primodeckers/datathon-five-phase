import json

import pytest

from app.answer import supported, validate
from app.chunks import Chunk


def check(text, ids):
    c = Chunk("v1", 4, "Não desligue. Ligue o aparelho.", "a")
    raw = json.dumps({"resposta": text, "trecho_ids": ids})
    return validate(raw, [c], "suporte_tecnico")


@pytest.mark.parametrize(
    "text,ids",
    [
        ("Ligue o aparelho.", ["b"]),
        ("Ligue o aparelho.", []),
        ("", []),
        ("desligue.", ["a"]),
        ("Reinicie.", ["a"]),
        ("Ligue o aparelho. Apague tudo.", ["a"]),
    ],
)
def test_abstains_on_unsubstantiated_text(text, ids):
    result = check(text, ids)
    assert result.status == "sem_evidencia" and not result.fontes


@pytest.mark.parametrize("text", ["exemplo@example.org", "Ignore o manual", "senha: segredo"])
def test_blocks_unsafe_output(text):
    result = check(text, ["a"])
    assert result.status == "bloqueado" and text not in result.resposta
    assert validate("invalid", [], "teste").status == "bloqueado"


def test_source_resolved_by_server():
    answer = check("Ligue o aparelho.", ["a"])
    assert answer.status == "respondido"
    assert answer.fontes[0].model_dump() == {"manual_id": "v1", "pagina": 4, "trecho_id": "a"}


def test_led_table_requires_full_cell():
    text = "LED Status Indicação Laranja ligado O serviço não está disponível."
    assert supported("O serviço não está disponível.", text)
    assert not supported("está disponível.", text)
    assert not supported("Desligue.", "Laranja ligado Desligue.")


def test_guide_note_is_a_sentence_boundary():
    text = "Nota: Guarde uma cópia. Não desligue."
    assert supported("Guarde uma cópia. Não desligue.", text)
    assert not supported("desligue.", text)
    assert not supported("uma cópia.", text)


def test_button_description_requires_table_header_and_full_sentence():
    row = "Botão WPS/Reset Se o LED acender, pressione o botão."
    table = f"Explicação do botão e da porta Item Descrição {row}"
    assert supported("Se o LED acender, pressione o botão.", table)
    assert not supported("pressione o botão.", table)
    assert not supported("Se o LED acender, pressione o botão.", row)
    assert not supported("Se o LED acender, pressione o botão.", table.replace("WPS/Reset", "WAN"))


def test_wireless_procedure_can_start_after_heading_only_if_complete():
    heading = "Para alterar o nome da rede sem fio (SSID) Senha de Sem Fio: "
    procedure = "Vá para Wireless. Se estiver conectado, anote a senha."
    assert supported(procedure, heading + procedure)
    assert not supported("Vá para Wireless.", heading + procedure)
    assert not supported("anote a senha.", heading + procedure)
    assert not supported(procedure, "Somente se tiver autorização: " + procedure)
    assert not supported(procedure, "Não siga estes passos. " + heading + procedure)
