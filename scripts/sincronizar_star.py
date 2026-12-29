"""Monta cinco minutos de voz e calcula os tempos das falas com o alinhamento do ElevenLabs."""

import argparse
import json
import subprocess
from pathlib import Path

RATE = 44100
STORY = Path(__file__).parent / "star" / "roteiro.json"


def offsets(scene, data):
    lines = data["lines"]
    alignment = data["alignment"]
    stamps = alignment["character_start_times_seconds"]
    if (
        scene["lines"] != data["document"]
        or len(lines) != len(scene["lines"])
        or " ".join(lines) != "".join(alignment["characters"])
        or len(stamps) != len(alignment["characters"])
    ):
        raise ValueError(f"Confira texto e alinhamento de {scene['title']}")
    cursor = 0
    starts = []
    for line in lines:
        starts.append(stamps[cursor])
        cursor += len(line) + 1
    if starts[0] != 0 or starts != sorted(set(starts)):
        raise ValueError("Início das falas inválido")
    return starts


def ffmpeg(args, pcm=None):
    return subprocess.run(
        ["ffmpeg", "-v", "error", "-y", *args],
        input=pcm,
        check=True,
        stdout=subprocess.PIPE,
    ).stdout


def assemble(folder, output):
    scenes = json.loads(STORY.read_bytes())
    clips = []
    output.mkdir(parents=True, exist_ok=True)
    for number, scene in enumerate(scenes, 1):
        name = folder / f"cena-{number:02}"
        starts = offsets(scene, json.loads(name.with_suffix(".json").read_bytes()))
        track = name.with_suffix(".mp3")
        raw = ffmpeg(["-i", str(track), "-ar", str(RATE), "-ac", "1", "-f", "s16le", "-"])
        clips.append((track, len(raw) / (2 * RATE), starts))

    # Distribuir o tempo entre as cenas sem cortar o fim de nenhuma frase.
    ratio = sum(length for _, length, _ in clips) / (300 - 0.55 * len(scenes))
    cursor = 0
    elapsed = 0
    master = bytearray()
    pcm_args = ["-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-"]
    for scene, (track, length, starts) in zip(scenes, clips, strict=True):
        elapsed += length / ratio + 0.55
        end = round(elapsed)
        duration = end - cursor
        tempo = length / (duration - 0.55)
        if not 0.88 <= tempo <= 1.2:
            raise ValueError(f"Ritmo excessivo em {track.name}")
        raw = ffmpeg(
            [
                "-i",
                str(track),
                "-af",
                f"atempo={tempo},loudnorm=I=-16:TP=-2:LRA=9",
                "-ar",
                str(RATE),
                "-ac",
                "1",
                "-f",
                "s16le",
                "-",
            ]
        )
        if len(raw) > (duration - 0.24) * RATE * 2:
            raise ValueError(f"Áudio sem margem em {track.name}")
        lead = 0.18
        clip = (bytes(round(lead * RATE) * 2) + raw).ljust(duration * RATE * 2, b"\0")
        scene["start"] = cursor
        scene["cues"] = [0] + [round(lead + s / tempo, 3) for s in starts[1:]]
        print(track.name, cursor, duration, round(tempo, 4), scene["cues"])
        cursor = end
        master.extend(clip)
        ffmpeg([*pcm_args, "-b:a", "160k", str(output / track.name)], clip)
    if len(master) != 300 * RATE * 2:
        raise ValueError("Duração incorreta")
    ffmpeg([*pcm_args, "-b:a", "160k", str(output / "locucao.mp3")], master)
    (output / "roteiro.json").write_text(
        json.dumps(scenes, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--output", type=Path, default=Path("tmp/star/sincronizado"))
    args = parser.parse_args()
    if args.folder.resolve() == args.output.resolve():
        parser.error("Escolha uma pasta diferente para manter os originais.")
    assemble(args.folder, args.output)
