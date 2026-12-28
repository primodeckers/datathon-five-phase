from app.chunks import split
from app.manual import Page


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


def test_steps_stay_whole_when_they_fit():
    step = "Conecte o cabo. "
    chunks = split([Page("v1", 12, step * 80)])
    assert len(chunks) > 1
    assert all(c.text.startswith("Conecte") and c.text.endswith("cabo.") for c in chunks)


def test_new_section_keeps_its_last_step():
    section = "Configure o horário. " * 25 + "Salve."
    p = Page("v1", 94, "Assunto anterior. " * 20 + "\n" + section)
    a, b = split([p])
    assert a.text.endswith("anterior.") and b.text == section
