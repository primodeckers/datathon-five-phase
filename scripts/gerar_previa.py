"""Monta a aula STAR em HTML autônomo, sem dependências de rede."""

import argparse
import json
from base64 import b64encode
from pathlib import Path

BASE = Path(__file__).parent / "star"
CLIPS = ("mlflow", "triagem", "chat", "bloqueio", "vazio", "drift")


def build(
    audio: Path | None = None, telas: Path | None = None, roteiro: Path = BASE / "roteiro.json"
) -> str:
    scenes = json.loads(roteiro.read_bytes())
    for i, scene in enumerate(scenes):
        scene["end"] = scenes[i + 1]["start"] if i + 1 < len(scenes) else 300
        cues = scene["cues"]
        if (
            len(cues) != len(scene["lines"])
            or not cues
            or cues[0] != 0
            or cues != sorted(set(cues))
            or scene["start"] + cues[-1] >= scene["end"]
        ):
            raise ValueError(f"Confira os tempos da cena {i + 1}")
    sound = None
    if audio:
        sound = "data:audio/mpeg;base64," + b64encode(audio.read_bytes()).decode("ascii")
    clips = {}
    if telas:
        for name in CLIPS:
            data = (telas / f"{name}.mp4").read_bytes()
            if data[4:8] != b"ftyp":
                raise ValueError(f"Confira a gravação {name}.mp4")
            clips[name] = "data:video/mp4;base64," + b64encode(data).decode("ascii")
    html = (BASE / "palco.html").read_text(encoding="utf8")
    return (
        html.replace("/*CENAS*/", (BASE / "cenas.js").read_text(encoding="utf8"))
        .replace("__ROTEIRO__", json.dumps(scenes, ensure_ascii=False).replace("<", r"\u003c"))
        .replace("__AUDIO__", json.dumps(sound))
        .replace("__TELAS__", json.dumps(clips))
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audio", type=Path, help="MP3 de 5 minutos alinhado ao roteiro")
    parser.add_argument("--telas", type=Path, help="Pasta com as seis gravações conferidas")
    parser.add_argument("--roteiro", type=Path, default=BASE / "roteiro.json")
    parser.add_argument("--output", type=Path, default=Path("tmp/previa-star.html"))
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(build(args.audio, args.telas, args.roteiro), encoding="utf8")
    print(args.output)
