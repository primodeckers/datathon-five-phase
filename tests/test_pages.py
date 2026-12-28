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
