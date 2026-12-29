import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from scripts.gerar_diagramas import PASTA, gerar

ROOT = Path(__file__).resolve().parents[1]
DOCS = [
    ROOT / "README.md",
    ROOT / "AGENTS.md",
    *(ROOT / "docs").glob("*.md"),
    *(ROOT / "reports").glob("*.md"),
]


@pytest.mark.parametrize("doc", DOCS, ids=lambda path: path.name)
def test_local_links_and_images(doc):
    text = doc.read_text(encoding="utf-8")
    targets = re.findall(r"\]\(([^)]+)\)", text)
    targets.extend(re.findall(r'<img\b[^>]*\bsrc="([^"]+)"', text))
    targets.extend(re.findall(r'<a\b[^>]*\bhref="([^"]+)"', text))
    for target in targets:
        if target.startswith(("http:", "https:", "#", "mailto:")):
            continue
        path = (doc.parent / target.split("#")[0]).resolve()
        assert path.is_relative_to(ROOT) and path.is_file(), target


def test_diagrams_are_embedded_without_playback_links():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    spec = (ROOT / "docs/especificacao.md").read_text(encoding="utf-8")
    for doc, diagram in [
        (readme, "pipeline"),
        (readme, "consulta"),
        (readme, "drift"),
        (readme, "nuvem"),
        (spec, "pipeline"),
        (spec, "consulta"),
        (spec, "manual-rag"),
        (spec, "drift"),
    ]:
        assert re.search(rf'<img src="(?:docs/)?visual/{diagram}\.svg" width="100%"', doc)
        assert "#animar" not in doc


def test_badges_below_cover():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    header = readme.split("docs/visual/copiloto.svg", 1)[1].split("## ", 1)[0]
    groups = re.findall(r'<p align="center">(.*?)</p>', header, re.DOTALL)
    assert groups and '<a href="docs/roteiro.md">' in groups[-1]
    badges = "".join(groups[:-1])
    assert not re.search(r"\b(?:fase|etapa)\s*\d+", header, re.IGNORECASE)
    tags = sorted((ROOT / "docs/visual/tags").glob("*.svg"))
    assert tags
    for badge in tags:
        title = ET.parse(badge).getroot().findtext("{*}title")
        assert title
        assert f'<img src="docs/visual/tags/{badge.name}" alt="{title}">' in badges


@pytest.mark.parametrize(
    "image", sorted((ROOT / "docs/visual").rglob("*.svg")), ids=lambda path: path.stem
)
def test_self_contained_vectors(image):
    root = ET.parse(image).getroot()
    assert root.get("viewBox")
    for element in root.iter():
        name = element.tag.split("}")[-1]
        if name == "animate":
            assert image.name == "amostra.svg"
            assert element.get("attributeName") == "width"
            assert int(element.attrib["to"]) > 0
        elif name.startswith("animate"):
            assert name == "animateMotion"
            assert element.attrib["repeatCount"] == "indefinite"
        assert name not in {"script", "set", "foreignObject"}
        for attr, value in element.attrib.items():
            assert not attr.lower().startswith("on")
            if attr.endswith("href"):
                assert value.startswith("#")
    css = "".join(root.itertext())
    assert "@import" not in css
    assert all(target.startswith("#") for target in re.findall(r"url\(([^)]+)\)", css))


@pytest.mark.parametrize("name", ["pipeline", "consulta", "drift", "nuvem", "manual-rag"])
def test_diagram_motion(name):
    root = ET.parse(PASTA / f"{name}.svg").getroot()
    css = root.findtext("{*}style")
    assert ":target" not in css and ":hover" not in css
    assert "stroke-dashoffset" in css and "animation: avancar" in css
    assert "animation: pulso" in css
    assert "prefers-reduced-motion: reduce" in css
    routes = root.findall(".//{*}path[@marker-end]")
    signals = root.findall(".//{*}animateMotion")
    assert len(routes) == (9 if name == "pipeline" else 7)
    assert [route.get("d") for route in routes] == [p.get("path") for p in signals]
    blocks = root.findall(".//{*}g[@class='bloco']")
    assert len(blocks) == (10 if name == "pipeline" else 8)
    for block in blocks:
        assert any(p.get("class", "").startswith("icone ") for p in block.findall(".//{*}path"))
        assert block.find("{*}circle") is not None


def test_generated_diagrams_are_current():
    for filename, svg in gerar().items():
        assert (PASTA / filename).read_text(encoding="utf-8") == svg
