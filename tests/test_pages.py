from unittest.mock import patch

import pytest
from reportlab.pdfgen.canvas import Canvas

from app.manual import pages, support_text


def test_page_order_and_origin(tmp_path):
    path = tmp_path / "test.pdf"
    pdf = Canvas(str(path))
    for title in ("Teste", "Conexão"):
        pdf.drawString(25, 90, title)
        pdf.showPage()
    pdf.save()
    first, second = pages(path, official=False)
    assert first.manual_id == second.manual_id
    assert (first.pagina, first.text, second.pagina, second.text) == (1, "Teste", 2, "Conexão")
    with pytest.raises(ValueError, match="incompatível"):
        pages(path)


def test_chapter_and_faq_layout():
    assert support_text(12, "Capítulo 2\n9\n1. Conecte o cabo.\n2. Aguarde 2 minutos.") == (
        "Conecte o cabo. Aguarde 2 minutos."
    )
    assert support_text(56, "Capítulo 11\n53") == ""
    assert support_text(14, "Capítulo 3\nTítulo") == ""
    assert support_text(99, "96\n• Rede Wi-\nFi\n1) Teste.") == "Rede Wi-Fi Teste."


@pytest.mark.parametrize("kind", ["invalid", "empty", "blank"])
def test_reject_unusable_pdf(tmp_path, kind):
    path = tmp_path / "test.pdf"
    if kind == "invalid":
        path.write_bytes(b"")
    else:
        pdf = Canvas(str(path))
        if kind == "blank":
            pdf.showPage()
        pdf.save()
    with pytest.raises(ValueError):
        pages(path, official=False)


def test_new_procedure_has_a_boundary():
    text = support_text(35, "Capítulo 7\n32\nOutro assunto.\n• Para alterar o nome:\n1. Escolha.")
    assert text == "Outro assunto.\nPara alterar o nome: Escolha."


def test_wrapped_heading():
    raw = "Capítulo 15\n91\n15. 10. Reiniciar\nRegularmente\nSalve."
    assert support_text(94, raw) == "Reiniciar Regularmente. Salve."


def test_loader_requires_verified_pdf_and_uses_physical_page(tmp_path):
    from langchain_core.documents import Document

    path = tmp_path / "source.pdf"
    path.write_bytes(b"guia")
    with patch("app.manual.PyPDFLoader") as loader:
        with pytest.raises(ValueError, match="incompatível"):
            pages(path)
        loader.assert_not_called()
        loader.return_value.lazy_load.return_value = [
            Document(page_content="Texto", metadata={"page": 8, "page_label": "6"})
        ]
        (page,) = pages(path, official=False)
        assert page.pagina == 9 and page.text == "Texto"
        loader.assert_called_once_with(str(path), mode="page", extract_images=False)


def test_changed_file_does_not_keep_old_hash(tmp_path):
    path = tmp_path / "source.pdf"
    path.write_bytes(b"antes")
    with patch("app.manual.PyPDFLoader") as loader:

        def swap():
            path.write_bytes(b"depois")
            return []

        loader.return_value.lazy_load.side_effect = swap
        with pytest.raises(ValueError, match="alterado"):
            pages(path, official=False)
