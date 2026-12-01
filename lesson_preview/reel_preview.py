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
"""Preview GIF of a tutor TikTok post's whiteboard, in the lesson board style.

    python lesson_preview/reel_preview.py --tiktok-root agent/lms/team/marketing/tiktok
        [--only <substr>,...] [--max 20] [--fps 8] [--force]

For each brief.json whose format has a board (voiceover-whiteboard,
talking-head-plus-whiteboard, text-on-screen), writes board_preview.gif beside it
(vertical 360x640): the hook as typed text, then on_screen_text handwritten line
by line. Briefs carry no per-line timing, so lines are spread evenly over
duration_seconds; once the voice track exists the timing should come from it.
Skipped when board_preview.json names the brief's current sha256.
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
from lesson_preview import latex_plain, wrap  # noqa: E402

W, H = 360, 640
BOARD_FORMATS = {"voiceover-whiteboard", "talking-head-plus-whiteboard", "text-on-screen"}
HOOK_S = 3.0


def build(brief: dict) -> tuple[B.Board, float]:
    dur = float(brief.get("duration_seconds") or 30)
    lines = [latex_plain(t) for t in brief.get("on_screen_text", []) if str(t).strip()]
    bd = B.Board(7)
    hook = str(brief.get("hook", "")).strip()
    start = 0.0
    if hook:
        words, rows, cur = hook.split(), [], ""
        for w in words:
            if len(cur) + len(w) > 22:
                rows.append(cur.strip())
                cur = ""
            cur += " " + w
        rows.append(cur.strip())
        bd.labels.append(B.Label("\n".join(rows), 0, H * .30, 22, 0, HOOK_S))
        start = HOOK_S
    if not lines:
        return bd, dur
    slot = (dur - start) / len(lines)
    y = 90.0
    for i, txt in enumerate(lines):
        h = 24.0
        while h > 15 and len(wrap(bd, txt, h, W - 32)) > 2:
            h -= 1
        strokes = []
        last = i == len(lines) - 1
        main, _, note = txt.partition("<-")
        main, note = main.strip(), note.strip()
        colour = B.GREEN if last else B.BLUE if main.lower().startswith("check") else B.CHALK
        ex = 16
        for ln in wrap(bd, main, h, W - 32):
            st, ex = bd.write(ln, 16, y + h, h, colour)
            strokes += st
            y += h * 1.45
        if note:  # "<- method mark": a pink note under the line, arrow pointing up at it
            nh = max(14, h * .75)
            nx = max(16, min(ex - 40, W - 16 - bd.text_width(note, nh)))
            ny = y + nh + 10
            strokes += B.arrow(bd, (min(ex - 6, W - 20), y - h * .3), (nx - 6, ny - nh * .4), B.PINK)
            st, _ = bd.write(note, nx, ny, nh, B.PINK)
            strokes += st
            y = ny + 6
        y += 14
        bd.add(strokes, start + i * slot, max(.4, slot - .4))
    return bd, dur


def render_brief(path: Path, fps=8, force=False) -> str:
    raw = path.read_bytes()
    brief = json.loads(raw)
    if brief.get("format") not in BOARD_FORMATS:
        return f"skip (format {brief.get('format')})"
    sha = hashlib.sha256(raw).hexdigest()
    meta_p = path.parent / "board_preview.json"
    if not force and meta_p.is_file():
        try:
            if json.loads(meta_p.read_text()).get("brief_sha256") == sha and (path.parent / "board_preview.gif").is_file():
                return "up to date"
        except ValueError:
            pass
    bd, dur = build(brief)
    n = bd.render(path.parent / "board_preview.gif", (W, H), dur + 1.0, fps)
    meta_p.write_text(json.dumps({"brief_sha256": sha, "duration_seconds": dur, "fps": fps, "frames": n,
                                  "timing": "even split (no voice timing yet)", "renderer": "factory/lesson_preview v2"}, indent=2) + "\n")
    return f"rendered {n} frames"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tiktok-root", required=True, type=Path)
    ap.add_argument("--only", default="")
    ap.add_argument("--max", type=int, default=20)
    ap.add_argument("--fps", type=int, default=8)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    only = [s for s in a.only.split(",") if s]
    done = 0
    for p in sorted(a.tiktok_root.rglob("brief.json")):
        rel = p.parent.relative_to(a.tiktok_root).as_posix()
        if only and not any(s in rel for s in only):
            continue
        if done >= a.max:
            break
        try:
            r = render_brief(p, a.fps, a.force)
        except Exception as e:
            r = f"FAILED: {type(e).__name__}: {e}"
        print(f"{rel}: {r}")
        if r.startswith("rendered"):
            done += 1
    print(f"done: {done} rendered")
    return 0


if __name__ == "__main__":
    sys.exit(main())
