import json
from pathlib import Path

import pytest

from scripts.sincronizar_star import offsets, word_times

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


def test_directors_script_matches_the_forty_lines():
    scenes = json.loads((ROOT / "scripts/star/roteiro.json").read_bytes())
    guide = (ROOT / "docs/star.md").read_text(encoding="utf8")
    rows = [line.split(" | ")[1] for line in guide.splitlines() if line.startswith("| 0")]
    assert len(rows) == 40
    assert rows == [line for scene in scenes for line in scene["lines"]]


def test_closing_uses_last_ten_seconds_of_the_same_preview():
    from scripts.gerar_previa import build

    html = build()
    assert "Final · 4:50" in html
    assert "closing(sec - 290)" in html
    assert "seek(290)" in html
    assert 'const endTitle = "Copiloto de suporte"' in html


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


def test_cue_uses_spoken_text_and_keeps_original_caption():
    scene = {"title": "Teste de áudio", "lines": ["API", "Teste"]}
    data = {
        "document": ["API", "Teste"],
        "lines": ["a pê i", "Teste"],
        "alignment": {
            "characters": list("a pê i Teste"),
            "character_start_times_seconds": [k / 10 for k in range(12)],
        },
    }
    assert offsets(scene, data) == [0, 0.7]
    assert word_times(data, 0.1, 1) == [[0.1], [0.8]]
    assert scene["lines"][0] == "API"
    data["alignment"]["characters"].pop()
    with pytest.raises(ValueError, match="alinhamento"):
        offsets(scene, data)


def test_preview_embeds_six_recordings_or_reports_missing_clip(tmp_path):
    from scripts.gerar_previa import CLIPS, build

    assert len(CLIPS) == 6
    with pytest.raises(FileNotFoundError):
        build(telas=tmp_path)
    for name in CLIPS:
        (tmp_path / f"{name}.mp4").write_bytes(b"0000ftypisom")
    html = build(telas=tmp_path)
    assert html.count("data:video/mp4;base64,") == 6
    assert "__TELAS__" not in html and "https://" not in html
    (tmp_path / "chat.mp4").write_bytes(b"")
    with pytest.raises(ValueError, match="chat.mp4"):
        build(telas=tmp_path)
