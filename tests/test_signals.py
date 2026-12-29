from unittest.mock import Mock

import pytest

from scripts.signals import signals


def test_only_four_signals_leave_the_pipeline():
    model = Mock()
    model.predict.return_value = ["outros", "compra"]
    frame = signals(["  AB  12  ", "privado@example.org"], model)
    model.predict.assert_called_once_with(["ab 12", "[dado]"])
    assert frame.to_dict("list") == {
        "caracteres": [5, 6],
        "palavras": [2, 1],
        "fracao_digitos": [0.4, 0],
        "categoria_prevista": ["outros", "compra"],
    }


@pytest.mark.parametrize("texts", [[], [" "], ["abc", ""]])
def test_empty_messages_are_not_silently_counted(texts):
    with pytest.raises(ValueError):
        signals(texts, Mock())


def test_unknown_category_cannot_enter_the_report():
    model = Mock()
    model.predict.return_value = ["privado@example.org"]
    with pytest.raises(ValueError, match="Categoria"):
        signals(["abc"], model)
