#!/usr/bin/env python3
"""A second listen to finished lesson audio, with a bigger speech model.

    LESSONS_PAT=... lesson_recheck.py --lessons-root _lessons --agent-root .agent \
        --classes maths/session/grade10/term1[,...] [--personas tutor_001] [--model medium.en] [--commit]

lesson_audio.py lets a sentence through up to two words off, because its small
speech model mishears subject words; such a part says "needs_listen", and
nobody listened. This hears every passed part again and writes what it heard
differently next to the manifest, voice/<persona>/recheck.json (private
lessons repo):

    {"model": "medium.en", "clips": {"seg00": {"sha256": "<mp3>", "errors": 2,
     "maths_ok": false, "differences": [{"said": "x minus 3", "heard": "x plus 3", "maths": true}]}}}

"maths" marks a difference in a number, sign, function, letter or "not".
Nothing is rejected here: whoever reads it lists the wrong parts in redo.json
(lesson_lines.load_redo), and the next Lesson audio run reads them again on new
seeds. A clip already heard (same sha256 and model) is skipped. Logs lesson
paths, keys and counts only, never text.
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "ci"))
import lesson_lines as L  # noqa: E402

RECHECK = "recheck.json"
CONTEXT = 4


def differences(reference: str, heard: str, wild: list | None = None) -> list[dict]:
    """[{"said", "heard", "maths"}] with a few words around each, spelling and
    sound-alikes folded as the voice check folds them. A respelled word or a
    name (`wild`) heard differently is not a difference."""
    from rokct_media.text.norm import _sign_or_letter, heard_as, norm_words

    a = norm_words(reference)
    b = heard_as(a, norm_words(heard))
    names = {w for d, _s in wild or [] for w in norm_words(d)}
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal" or "".join(a[i1:i2]) == "".join(b[j1:j2]):
            continue
        said, got = a[i1:i2], b[j1:j2]
        if said and set(said) <= names:
            continue
        out.append({"said": " ".join(a[max(0, i1 - CONTEXT):i2 + CONTEXT]),
                    "heard": " ".join(b[max(0, j1 - CONTEXT):j2 + CONTEXT]),
                    "maths": any(w.isdigit() or _sign_or_letter(w) for w in said + got)})
    return out


def todo(lessons_root: Path, agent: Path, classes: list[str], personas: set[str], model: str,
         voices: dict) -> list[dict]:
    """Every passed clip of the classes that this model has not heard yet."""
    import pronunciations
    pron, names, caps = pronunciations.load(), L.persona_names(agent), L.curriculum_root(lessons_root)
    out = []
    for folder in L.discover(lessons_root):
        rel = str(folder.relative_to(caps))
        if not any(rel.startswith(c.rstrip("/") + "/") for c in classes):
            continue
        r = L.roles(lessons_root, folder)
        for persona in dict.fromkeys(p for p in (r["first"], r["second"], r["host"]) if p in voices):
            mp = L.manifest_path(caps, r, persona)
            if (personas and persona not in personas) or not mp.is_file():
                continue
            done = {e["key"]: e for e in json.loads(mp.read_text(encoding="utf-8")).get("lines", [])}
            rec = load(mp.with_name(RECHECK))
            heard = rec["clips"] if rec.get("model") == model else {}
            for it in L.build_items(lessons_root, folder, r, persona, pron, names):
                e = done.get(it["key"])
                if not e or not e.get("asset") or e.get("render_sha256") != it["render_sha256"]:
                    continue  # not read yet, or its text changed since: read again anyway
                if heard.get(it["key"], {}).get("sha256") == e["sha256"]:
                    continue
                out.append({"record": mp.with_name(RECHECK), "lesson": rel, "persona": persona, "key": it["key"],
                            "asset": e["asset"], "sha256": e["sha256"], "text": it["asr_text"], "wild": it["asr_wild"]})
    return out


def load(p: Path) -> dict:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def result(clip: dict, heard: str) -> dict:
    from rokct_media.text.norm import maths_match
    from rokct_media.text.pronounce import word_errors_wild
    return {"sha256": clip["sha256"], "errors": word_errors_wild(clip["text"], heard, clip["wild"]),
            "maths_ok": maths_match(clip["text"], heard),
            "differences": differences(clip["text"], heard, clip["wild"])}


def save(record: Path, model: str, key: str, res: dict) -> None:
    rec = load(record)
    if rec.get("model") != model:
        rec = {"model": model, "clips": {}}
    rec["clips"][key] = res
    record.write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def fetch(clip: dict, repo: str, tmp: str) -> Path:
    from lesson_stems import gh, sha256
    a = clip["asset"]
    gh("release", "download", a["tag"], "--repo", repo, "--pattern", a["name"], "--dir", tmp, "--clobber")
    p = Path(tmp) / a["name"]
    if sha256(p) != clip["sha256"]:
        raise ValueError("asset hash differs from the manifest")
    return p


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lessons-root", required=True)
    ap.add_argument("--agent-root", required=True)
    ap.add_argument("--classes", required=True)
    ap.add_argument("--personas", default="")
    ap.add_argument("--model", default="medium.en")
    ap.add_argument("--repo", default="RokctAI/lessons")
    ap.add_argument("--minutes", type=float, default=300)
    ap.add_argument("--commit", action="store_true")
    args = ap.parse_args(argv)
    root = Path(args.lessons_root).resolve()
    clips = todo(root, Path(args.agent_root).resolve(), [c for c in args.classes.split(",") if c],
                 {p for p in args.personas.split(",") if p}, args.model, L.load_voices())
    print(f"{len(clips)} clip(s) to hear", flush=True)
    if not clips:
        return 0
    from faster_whisper import WhisperModel
    asr = WhisperModel(args.model, device="cpu", compute_type="int8",
                       download_root=os.environ.get("ASR_DOWNLOAD_ROOT") or None)
    started, touched, wrong = time.time(), set(), 0
    for n, c in enumerate(clips, 1):
        if time.time() - started > args.minutes * 60:
            print(f"::notice::time budget reached, {len(clips) - n + 1} clip(s) left for the next run")
            break
        with tempfile.TemporaryDirectory() as tmp:
            try:
                segs, _ = asr.transcribe(str(fetch(c, args.repo, tmp)), beam_size=5, language="en")
                heard = " ".join(s.text.strip() for s in segs)
            except Exception as exc:  # noqa: BLE001 - one bad clip must not stop the rest
                print(f"::warning::{c['lesson']} {c['persona']}/{c['key']}: {type(exc).__name__}")
                continue
        res = result(c, heard)
        wrong += not res["maths_ok"]
        save(c["record"], args.model, c["key"], res)
        touched.add(str(c["record"].relative_to(root)))
        print(f"[{n}/{len(clips)}] {c['lesson']} {c['persona']}/{c['key']}: errors={res['errors']} "
              f"maths_ok={res['maths_ok']}", flush=True)
    print(f"{wrong} clip(s) with a number, sign or letter heard differently")
    if args.commit and touched:
        from lesson_stems import commit_push
        commit_push(root, sorted(touched), f"Lesson audio heard again: {len(touched)} part record(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
