import pytest

from app.text import clean_text, group_key


@pytest.mark.parametrize(
    "value",
    [
        "cliente+teste@example.org",
        "123.456.789-00",
        "12345678900",
        "+55 (11) 98888-1234",
        "1133334444",
        "98888-1234",
    ],
)
def test_redaction(value):
    text = clean_text(f"  ERRO\t{value}\nna conexão")
    assert text == "erro [dado] na conexão"
    assert clean_text(text) == text


def test_key_ignores_diacritics_and_punctuation():
    assert group_key("CONEXÃO?") == group_key(" conexao ")
