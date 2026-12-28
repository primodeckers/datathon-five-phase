import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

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
    for doc, diagram in [(readme, "triagem"), (spec, "triagem"), (spec, "chat")]:
        assert re.search(rf"!\[[^\]]+\]\((?:docs/)?visual/fluxo-{diagram}\.svg\)", doc)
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
        assert not name.startswith("animate")
        assert name not in {"script", "set", "foreignObject"}
        for attr, value in element.attrib.items():
            assert not attr.lower().startswith("on")
            if attr.endswith("href"):
                assert value.startswith("#")
    css = "".join(root.itertext())
    assert "@import" not in css
    assert all(target.startswith("#") for target in re.findall(r"url\(([^)]+)\)", css))


@pytest.mark.parametrize("name", ["triagem", "chat"])
def test_diagram_motion(name):
    root = ET.parse(ROOT / f"docs/visual/fluxo-{name}.svg").getroot()
    css = "".join(root.itertext())
    assert ":target" not in css and ":hover" not in css
    assert ".signal { animation: travel " in css
    assert ".icon { animation: lift " in css
    reduced = css.split("@media (prefers-reduced-motion: reduce)", 1)[1]
    assert ".signal { animation-duration:" in reduced
    assert ".icon { animation-duration:" in reduced
    assert not re.search(r"(?:\*|\.icon|\.signal)\s*\{[^}]*animation:\s*none", reduced)
    links = root.findall(".//{*}path[@marker-end]")
    signals = root.findall(".//{*}g[@class='signal']")
    assert len(links) == len(signals) == 7
    assert "@keyframes travel" in css
    icons = [g for g in root.findall(".//{*}g") if "icon" in g.get("class", "").split()]
    assert len(icons) == 8
    assert all(not icon.findall(".//{*}text") for icon in icons)
    assert "@keyframes lift" in css
