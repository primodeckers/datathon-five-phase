import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_storyboard_covers_five_minutes():
    scenes = json.loads((ROOT / "scripts/star/roteiro.json").read_bytes())
    assert list(dict.fromkeys(s["phase"] for s in scenes)) == [
        "Situação",
        "Tarefa",
        "Ação",
        "Resultado",
    ]
    starts = [s["start"] for s in scenes] + [300]
    assert starts[0] == 0
    for scene, end in zip(scenes, starts[1:], strict=True):
        assert 4 <= (end - scene["start"]) / len(scene["lines"]) <= 10
        assert scene["title"] and all(scene["lines"])
        assert len(scene["lines"]) == len(scene["cues"])
        assert scene["cues"][0] == 0
        assert scene["cues"] == sorted(set(scene["cues"]))
        assert scene["cues"][-1] < end - scene["start"]


def test_story_uses_reported_drift_counts():
    report = json.loads((ROOT / "reports/drift.json").read_bytes())
    script = (ROOT / "scripts/star/roteiro.json").read_text(encoding="utf8")
    control = report["controle"]["categorias"]["suporte_tecnico"]
    changed = report["simulacao"]["categorias"]["suporte_tecnico"]
    assert f"de {control} para {changed}" in script
    assert f"{changed - control} classificações" in script
    assert f"{report['substituicoes']} descrições" in script


def test_preview_contains_only_local_drawings_and_optional_sound(tmp_path):
    from scripts.gerar_previa import build

    html = build()
    assert "<canvas" in html and "function frame(" in html
    assert "__ROTEIRO__" not in html and "__AUDIO__" not in html
    assert not any(tag in html for tag in ("<img", "<video", "https://", "data:image"))
    assert "data:audio" not in html
    sound = tmp_path / "teste.mp3"
    sound.write_bytes(b"ID3")
    assert "data:audio/mpeg;base64,SUQz" in build(sound)
