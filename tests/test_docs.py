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
    for target in targets:
        if target.startswith(("http:", "https:", "#", "mailto:")):
            continue
        path = (doc.parent / target.split("#")[0]).resolve()
        assert path.is_relative_to(ROOT) and path.is_file(), target


@pytest.mark.parametrize(
    "image", sorted((ROOT / "docs/visual").glob("*.svg")), ids=lambda path: path.name
)
def test_static_vectors(image):
    root = ET.parse(image).getroot()
    assert root.get("viewBox")
    for element in root.iter():
        name = element.tag.split("}")[-1]
        assert not name.startswith("animate")
        assert name not in {"script", "set", "foreignObject"}
    assert "@keyframes" not in image.read_text(encoding="utf-8")
