# Copyright (c) 2026 ROKCT INTELLIGENCE (PTY) LTD
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published
# by the Free Software Foundation, version 3.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.
"""Preview GIF of a lesson as the app's board will play it (handwritten board).

    python lesson_preview/lesson_preview.py --lessons-root _lessons [--only <substr>,...]
        [--max 20] [--fps 8] [--force] [--audio-seconds S]

For every session package with a good animations.export.json, renders preview.gif
beside it (portrait phone, 390x844) plus preview.json (what it was made from).

Timing: the GIF plays the export's own clock. Every primitive starts exactly at its
exported "time" and is laid out live (board_layout.py, mirrored by the Dart player),
so the board never drifts from the voice. The release stretches this same clock linearly to
the real audio length (lesson_manifest.align_animations); pass --audio-seconds to
preview on the audio clock instead. Nothing in manim_scene.py is read or changed.

Skipped (unchanged) when preview.json already names the current export's sha256.
"""
from __future__ import annotations

import argparse
import hashlib
import json

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import board as B  # noqa: E402
import board_layout as BL  # noqa: E402

EXPORT = "animations.export.json"
W, H = 390, 844
TOP, BOT = .14 * H, .68 * H  # the player's content area (lesson_player_page.dart)
MARGIN = BL.MARGIN
latex_plain, wrap_text = BL.latex_plain, BL.wrap
DRAWABLE = {"text", "line", "rect", "circle", "dot", "camera_move", "band_start"}


def wrap(_bd, s, h, maxw):  # kept for reel_preview
    return BL.wrap(s, h, maxw)


def build(anim: dict) -> tuple[B.Board, BL.Layout, float]:
    """Feed the export to the live layout in time order, exactly as the app does."""
    prims = [p for p in anim["primitives"] if p.get("primitive") in DRAWABLE]
    prims += [{"primitive": "camera_move", "target": c["target"], "time": c["time"]} for c in anim.get("camera", [])]
    prims.sort(key=lambda p: p.get("time", 0))
    duration = float(anim.get("duration_seconds") or (prims[-1]["time"] + 5 if prims else 5))
    lay = BL.Layout(W, H)
    groups: dict[float, list] = {}
    for p in prims:
        groups.setdefault(round(p.get("time", 0), 3), []).append(p)
    for t, ps in groups.items():
        lay.add_group(ps, t)
    bd = B.Board()
    bd.items = lay.items
    if lay.title:
        txt, t = lay.title
        bd.labels.append(B.Label(txt, 0, H * .30, 34, t, t + BL.TITLE_BIG_MS / 1000, screen=True))
        bd.labels.append(B.Label(txt, MARGIN, TOP - 30, 14, t + BL.TITLE_BIG_MS / 1000, 1e9, center=False, color=(200, 205, 215), screen=True))
    return bd, lay, duration


def scale_to(anim: dict, audio_seconds: float) -> dict:
    """Same linear stretch as lesson_manifest.align_animations (no file written)."""
    k = audio_seconds / (anim.get("duration_seconds") or 1.0)
    out = json.loads(json.dumps(anim))
    for p in out["primitives"]:
        p["time"] = round(p.get("time", 0) * k, 2)
    for c in out.get("camera", []):
        c["time"] = round(c["time"] * k, 2)
    out["duration_seconds"] = round(audio_seconds, 2)
    return out


def render_folder(folder: Path, fps=8, force=False, audio_seconds=None, max_seconds=None) -> str:
    exp = folder / EXPORT
    raw = exp.read_bytes()
    anim = json.loads(raw)
    if anim.get("export_failed") or "primitives" not in anim:
        return "skip (export failed)"
    sha = hashlib.sha256(raw).hexdigest()
    meta_p = folder / "preview.json"
    if not force and meta_p.is_file():
        try:
            if json.loads(meta_p.read_text()).get("export_sha256") == sha and (folder / "preview.gif").is_file():
                return "up to date"
        except ValueError:
            pass
    if audio_seconds:
        anim = scale_to(anim, audio_seconds)
    bd, lay, duration = build(anim)
    frames = bd.render(folder / "preview.gif", (W, H), duration + 1.5, fps, lay.camera_at, B.phone_chrome,
                       max_seconds=max_seconds, active_band=lay.band_at)
    meta = {"export_sha256": sha, "clock": "audio" if audio_seconds else "scene", "duration_seconds": round(duration, 2),
            "fps": fps, "frames": frames, "size": [W, H], "renderer": "factory/lesson_preview v3"}
    meta_p.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return f"rendered {frames} frames"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--lessons-root", required=True, type=Path)
    ap.add_argument("--only", default="", help="comma-separated substrings of lesson paths")
    ap.add_argument("--max", type=int, default=20)
    ap.add_argument("--fps", type=int, default=8)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--audio-seconds", type=float)
    ap.add_argument("--max-seconds", type=float, help="cut the preview short (testing)")
    a = ap.parse_args(argv)
    only = [s for s in a.only.split(",") if s]
    found = sorted(p.parent for p in (a.lessons_root / "school" / "curriculum").rglob(EXPORT))
    done = 0
    for folder in found:
        rel = folder.relative_to(a.lessons_root).as_posix()
        if only and not any(s in rel for s in only):
            continue
        if done >= a.max:
            break
        try:
            r = render_folder(folder, a.fps, a.force, a.audio_seconds, a.max_seconds)
        except Exception as e:  # one bad lesson must not stop the batch
            r = f"FAILED: {type(e).__name__}: {e}"
        print(f"{rel}: {r}")
        if r.startswith("rendered"):
            done += 1
    print(f"done: {done} rendered")
    return 0


if __name__ == "__main__":
    sys.exit(main())
