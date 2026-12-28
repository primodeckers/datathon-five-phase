from pypdf import PdfReader

from scripts.build_manual import PAGES, PDF, build


def test_published_manual(tmp_path):
    path = tmp_path / "manual.pdf"
    build(path)
    assert path.read_bytes() == PDF.read_bytes()
    for page, sections in zip(PdfReader(path).pages, PAGES, strict=True):
        assert " ".join(sections) in " ".join(page.extract_text().split())
