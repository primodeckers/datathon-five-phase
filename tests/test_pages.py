import pytest
from reportlab.pdfgen.canvas import Canvas

from app.manual import pages
from scripts.build_manual import PAGES


def test_page_order_and_origin(tmp_path):
    path = tmp_path / "test.pdf"
    pdf = Canvas(str(path))
    for title in ("Teste", "Conexão"):
        pdf.drawString(25, 90, title)
        pdf.showPage()
    pdf.save()
    first, second = pages(path)
    assert first.manual_id == second.manual_id != pages()[0].manual_id
    assert (first.pagina, first.text, second.pagina, second.text) == (1, "Teste", 2, "Conexão")
    assert [p.text for p in pages()] == [f"{title}. {body} {check}" for title, body, check in PAGES]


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
        pages(path)
