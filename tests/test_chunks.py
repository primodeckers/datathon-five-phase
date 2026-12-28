from app.chunks import split
from app.manual import Page, pages


def test_split_is_page_local_and_stable():
    long = Page("abc", 1, "x" * 680 + "a" * 120 + "b" * 540)
    sample = [long, Page("abc", 2, "Texto curto")]
    a, b, c = split(sample)
    assert len(a.text) == 800 and b.text == "a" * 120 + "b" * 540
    assert c.pagina == 2 and c.text == "Texto curto"
    assert a.pagina == b.pagina == 1
    assert len({a.trecho_id, b.trecho_id, c.trecho_id}) == 3
    assert split(sample) == [a, b, c]
    assert split([Page("xyz", 1, long.text)])[0].trecho_id != a.trecho_id
    assert len(split(pages())) == 8
