#!/usr/bin/env python3
"""Try a new speaker's voice before it is switched on: clean a raw recording,
cut the best stretch as the reference, and read real lesson lines with it.

    python voice_batch/voice_try.py ref  --incoming .voices/voices/incoming --persona tutor_002 \
        --name "John Petersen" --out DIR
    python voice_batch/voice_try.py read --lessons-root _lessons --agent-root .agent --persona tutor_002 \
        --lesson <rel> --model-path <snapshot> --out DIR

`ref` writes DIR/ref.wav (24 kHz mono, -25 dBFS RMS, REF_MIN to REF_MAX
seconds from one stretch, starting and ending in a pause) and DIR/try.json.
`read` measures the reference's pitch, renders the persona's own first lines
of that lesson the way the lesson batch does (one sentence at a time, the
take nearest the reference's pitch), and writes DIR/sample-<n>.mp3.

This switches nothing on. A persona speaks in lessons only once the owner has
listened and said yes; then ref.wav goes to voices/refs/ in the voice repo and
the persona gets its entry in lesson_voices.json, with the numbers from
try.json. PUBLIC-REPO SAFETY: the recording's file name is never printed (it
may name a person), nor any lesson text.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

SR = 24000
AUDIO = {".wav", ".mp3", ".m4a", ".ogg", ".opus", ".aac", ".amr", ".3gp", ".flac", ".webm", ".mp4"}
FRAME_S = 0.02
REF_MIN, REF_IDEAL, REF_MAX = 20.0, 23.0, 26.0
PAUSE_S = 0.16          # a quiet spell this long is a place to cut
LONG_PAUSE_S = 0.9      # the voice maker copies long gaps, so a stretch with one scores lower
RMS_DB = -25.0
SEEDS = (11, 22)
SENTENCES, SAMPLES = 5, 2


class TryError(Exception):
    pass


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def find_recording(incoming: Path, name: str) -> Path:
    """The recording for `name`: the file called after the character, else
    the only recording in the folder. Never guesses between two."""
    files = sorted(p for p in incoming.iterdir() if p.is_file() and p.suffix.lower() in AUDIO) \
        if incoming.is_dir() else []
    named = [p for p in files if slug(p.stem).startswith(slug(name)) or slug(p.stem) == slug(name.split()[0])]
    pick = named or files
    if len(pick) != 1:
        raise TryError(f"{len(files)} recording(s) in the folder, {len(named)} of them named after the character; "
                       "need exactly one")
    return pick[0]


def clean(src: Path, dst: Path) -> None:
    """Mono 24 kHz, rumble and steady noise taken down (a light setting: a
    strong one leaves a watery sound that the voice maker copies)."""
    subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-i", str(src), "-vn", "-ac", "1",
                    "-ar", str(SR), "-af", "highpass=f=70,afftdn=nr=10:nf=-40:tn=1", "-c:a", "pcm_s16le", str(dst)],
                   check=True)


def read_wav(p: Path):
    import numpy as np
    with wave.open(str(p), "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype("float64") / 32768.0


def write_wav(p: Path, x) -> None:
    import numpy as np
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def frames_db(x):
    import numpy as np
    n = int(SR * FRAME_S)
    f = x[: len(x) // n * n].reshape(-1, n)
    return 10 * np.log10((f ** 2).mean(axis=1) + 1e-12)


def pauses(db) -> tuple[list[tuple[int, int]], float, float]:
    """([(first, last+1) quiet frames], speech level, noise level)."""
    import numpy as np
    noise, speech = float(np.percentile(db, 5)), float(np.percentile(db, 85))
    cut = max(noise + 6.0, speech - 26.0)
    quiet, out, start = db < min(cut, speech - 10.0), [], None
    for i, q in enumerate(list(quiet) + [False]):
        if q and start is None:
            start = i
        elif not q and start is not None:
            if (i - start) * FRAME_S >= PAUSE_S:
                out.append((start, i))
            start = None
    return out, speech, noise


def best_stretch(db) -> tuple[int, int]:
    """(first, last+1) frame of the stretch to use: between two pauses, near
    REF_IDEAL seconds, even in loudness and without long gaps."""
    import numpy as np
    ps, _speech, _noise = pauses(db)
    n = len(db)
    starts = [0] + [max(a, b - 4) for a, b in ps]
    ends = [min(b, a + 6) for a, b in ps] + [n]
    best = None
    for s in starts:
        for e in ends:
            sec = (e - s) * FRAME_S
            if not REF_MIN <= sec <= REF_MAX:
                continue
            gaps = [(b - a) * FRAME_S for a, b in ps if a > s and b < e]
            loud = [db[i:i + 50].max() for i in range(s, e - 50, 50)]
            score = (float(np.std(loud)) + 4.0 * sum(max(0.0, g - LONG_PAUSE_S) for g in gaps)
                     + 0.4 * abs(sec - REF_IDEAL))
            if best is None or score < best[0]:
                best = (score, s, e)
    if best is None:
        raise TryError(f"no clean stretch of {REF_MIN:.0f} to {REF_MAX:.0f} s between two pauses "
                       f"(the recording is {n * FRAME_S:.0f} s long); a longer recording is needed")
    return best[1], best[2]


def cmd_ref(args) -> int:
    import numpy as np
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    whole = out / "_whole.wav"
    clean(find_recording(Path(args.incoming), args.name), whole)
    x = read_wav(whole)
    whole.unlink()
    db = frames_db(x)
    s, e = best_stretch(db)
    k = int(SR * FRAME_S)
    y = x[s * k:e * k].copy()
    fade = np.linspace(0, 1, int(SR * 0.01))
    y[:len(fade)] *= fade
    y[-len(fade):] *= fade[::-1]
    clipped = float((np.abs(y) > 0.985).mean())
    y *= 10 ** (RMS_DB / 20) / math.sqrt(float((y ** 2).mean()) + 1e-12)
    write_wav(out / "ref.wav", y)
    _p, speech, noise = pauses(db)
    info = {"persona": args.persona, "recording_seconds": round(len(x) / SR, 1),
            "ref_seconds": round(len(y) / SR, 2), "ref_from_second": round(s * FRAME_S, 2),
            "speech_over_noise_db": round(speech - noise, 1), "clipped_share": round(clipped, 5),
            "ref_sha256": hashlib.sha256((out / "ref.wav").read_bytes()).hexdigest()}
    (out / "try.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(info))
    return 0


def median_f0(path: Path, lo: float = 60.0, hi: float = 400.0) -> float:
    import librosa
    import numpy as np
    w, _ = librosa.load(str(path), sr=16000, mono=True)
    f, v, _ = librosa.pyin(w, fmin=lo, fmax=hi, sr=16000, frame_length=1024, hop_length=256)
    return float(np.nanmedian(f[v])) if v.any() else 0.0


def sample_lines(items: list[dict]) -> list[list[str]]:
    """The persona's first script parts, the first SENTENCES of each."""
    segs = [it for it in items if it["key"].startswith("seg")] or items
    return [list(it["render_text"][:SENTENCES]) for it in segs[:SAMPLES]]


def cmd_read(args) -> int:
    import lesson_lines as L
    import mp3
    import numpy as np
    import pronunciations
    out, agent, lessons = Path(args.out), Path(args.agent_root).resolve(), Path(args.lessons_root).resolve()
    folder = L.curriculum_root(lessons) / args.lesson
    r = L.roles(lessons, folder)
    if args.persona not in (r["first"], r["second"], r["host"]):
        raise TryError(f"{args.persona} doesn't speak in this lesson")
    items = L.build_items(lessons, folder, r, args.persona, pronunciations.load(), L.persona_names(agent))
    parts, work = sample_lines(items), out / "_work"
    work.mkdir(parents=True, exist_ok=True)
    jobs = [{"key": f"{i}.{j}", "text": t, "seed": s, "out": str(work / f"{i}-{j}-{s}.wav")}
            for i, part in enumerate(parts, 1) for j, t in enumerate(part) for s in SEEDS]
    (work / "jobs.json").write_text(json.dumps(jobs), encoding="utf-8")
    subprocess.run([sys.executable, str(HERE / "render_takes.py"), "--jobs", str(work / "jobs.json"),
                    "--ref", str(out / "ref.wav"), "--scripts-dir", str(agent / "lms/team/scripts"),
                    "--model-path", args.model_path, "--ddpm-steps", str(args.ddpm_steps)], check=True)
    target, chosen = median_f0(out / "ref.wav"), []
    for i, part in enumerate(parts, 1):
        voice = [np.zeros(SR // 5)]
        for j in range(len(part)):
            takes = [p for p in (work / f"{i}-{j}-{s}.wav" for s in SEEDS) if p.is_file()]
            if not takes:
                raise TryError(f"sample {i}: a sentence didn't render")
            f0, take = min(((median_f0(p), p) for p in takes), key=lambda c: abs(c[0] - target))
            chosen.append(f0)
            voice += [read_wav(take), np.zeros(int(SR * 0.3))]
        write_wav(work / f"sample-{i}.wav", np.concatenate(voice))
        mp3.encode(work / f"sample-{i}.wav", out / f"sample-{i}.mp3")
    info = json.loads((out / "try.json").read_text(encoding="utf-8"))
    info |= {"ref_f0_hz": round(target, 1), "read_f0_hz": round(float(np.median(chosen)), 1),
             "read_f0_spread_hz": round(float(np.percentile(chosen, 90) - np.percentile(chosen, 10)), 1),
             "ddpm_steps": args.ddpm_steps or 10, "lesson": args.lesson}
    (out / "try.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    for p in sorted(work.iterdir()):
        p.unlink()
    work.rmdir()
    print(json.dumps(info))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("ref")
    p.add_argument("--incoming", required=True)
    p.add_argument("--name", required=True, help="the character's name, as in the persona record")
    p.add_argument("--persona", required=True)
    p.add_argument("--out", required=True)
    p = sub.add_parser("read")
    for a in ("--lessons-root", "--agent-root", "--persona", "--lesson", "--model-path", "--out"):
        p.add_argument(a, required=True)
    p.add_argument("--ddpm-steps", type=int, default=0)
    args = ap.parse_args(argv)
    try:
        return {"ref": cmd_ref, "read": cmd_read}[args.cmd](args)
    except TryError as exc:
        print(f"::error::{exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
