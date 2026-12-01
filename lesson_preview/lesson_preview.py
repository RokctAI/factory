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
exported "time"; writing is squeezed so it always ends before the next event, so the
board never drifts from the voice. The release stretches this same clock linearly to
the real audio length (lesson_manifest.align_animations); pass --audio-seconds to
preview on the audio clock instead. Nothing in manim_scene.py is read or changed.

Skipped (unchanged) when preview.json already names the current export's sha256.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import board as B  # noqa: E402

EXPORT = "animations.export.json"
W, H = 390, 844
TOP, BOT = .14 * H, .68 * H  # the player's content area (lesson_player_page.dart)
MARGIN = 16
DRAWABLE = {"text", "line", "rect", "circle", "dot"}


def latex_plain(s: str) -> str:
    """Tex/MathTex source -> plain board text (single-line handwriting)."""
    s = s.replace("$", "").replace("{,}", ",")
    s = re.sub(r"\\text\{([^}]*)\}", r"\1", s)
    for _ in range(3):
        s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"\1/\2", s)
        s = re.sub(r"\\sqrt\{([^{}]*)\}", r"sqrt(\1)", s)
    s = s.replace("^\\circ", "°").replace("{,}", ",").replace("^{-1}", "⁻¹")
    rep = {r"\times": "x", r"\div": "÷", r"\theta": "θ", r"\pi": "π", r"\cdot": "·",
           r"\quad": "   ", r"\;": " ", r"\,": " ", r"\!": "", r"\leq": "<=", r"\geq": ">=",
           r"\neq": "!=", r"\approx": "~", r"\pm": "+/-", r"\left": "", r"\right": ""}
    for k, v in rep.items():
        s = s.replace(k, v)
    s = re.sub(r"\\([a-zA-Z]+)", r"\1", s)  # \sin -> sin
    s = s.replace("{", "").replace("}", "").replace("^", "").replace("_", "")
    s = s.replace("⁻¹", "^-1").replace("θ", "theta").replace("π", "pi").replace("÷", "/").replace("·", ".")
    for k, v in {"−": "-", "²": "^2", "³": "^3", "←": "<-", "→": "->", "≤": "<=", "≥": ">=", "≠": "!=",
                 "×": "x", "√": "sqrt", "°": "°", "“": '"', "”": '"', "‘": "'"}.items():
        s = s.replace(k, v)
    s = s.replace("—", "-").replace("–", "-").replace("’", "'")
    return re.sub(r"\s+", " ", s).strip()


def wrap(bd: B.Board, s: str, h: float, maxw: float) -> list[str]:
    lines, cur = [], ""
    for w in s.split(" "):
        n = (cur + " " + w).strip()
        if cur and bd.text_width(n, h) > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = n
    return lines + [cur] if cur else lines


# The board is one big scratchpad sheet. Each band gets its own patch, laid out
# by a walk that never repeats a direction twice in a row (see _walk), and each step is a bit shorter than a screen so the edge of the
# earlier work stays in view.
STEP_X = round(W * .9)
STEP_Y = 560  # patches below/above sit just past the content area; overflow still has room
PAN_S = 1.6
TEXT_RIGHT = 44  # keep text clear of the next patch's peek


DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]


def _walk(n: int = 64, seed: int = 11) -> list[tuple[int, int]]:
    """Where each band's patch sits on the sheet, in grid cells: a walk that never
    keeps its heading (every move turns 90 degrees or more) and never lands on an earlier patch, the way
    a teacher moves to a fresh part of the board in some new direction."""
    import random as _r
    rng, cells, last = _r.Random(seed), [(0, 0)], None
    for _ in range(n - 1):
        x, y = cells[-1]
        turn = lambda d: last is None or d[0] * last[0] + d[1] * last[1] <= 0  # a real turn: 90 degrees or more
        opts = [d for d in DIRS if turn(d) and (x + d[0], y + d[1]) not in cells] or [d for d in DIRS if turn(d)]
        # stay on one board: prefer fresh spots close to where the lesson started
        opts.sort(key=lambda d: abs(x + d[0]) + abs(y + d[1]) + rng.random() * 1.5)
        d = opts[0]
        cells.append((x + d[0], y + d[1]))
        last = d
    return cells


WALK = _walk()


def band_origin(k: int) -> tuple[float, float]:
    cx, cy = WALK[max(0, k) % len(WALK)]
    return cx * STEP_X, cy * STEP_Y


GEO_DROP = 40  # drawings sit a little lower, clear of the patch's question line


def geo(x: float, y: float) -> tuple[float, float]:
    wx, wy = to_world(x, y)
    return wx, wy + GEO_DROP


def to_world(x: float, y: float) -> tuple[float, float]:
    band = int(y // 1)
    bx, by = band_origin(band)
    return bx + x * W, by + TOP + (y - band) * (BOT - TOP)


def build(anim: dict, seed: int = 5) -> tuple[B.Board, list, float]:
    prims = [p for p in anim["primitives"] if p.get("primitive") in DRAWABLE]
    prims.sort(key=lambda p: p.get("time", 0))
    cams = [c for c in anim.get("camera", [])] + [
        {"time": p["time"], "target": p["target"]} for p in anim["primitives"] if p.get("primitive") in ("camera_move", "band_start") and isinstance(p.get("target"), dict)]
    cams.sort(key=lambda c: c["time"])
    duration = float(anim.get("duration_seconds") or (prims[-1]["time"] + 5 if prims else 5))
    times = sorted({round(p.get("time", 0), 3) for p in prims} | {round(c["time"], 3) for c in cams} | {duration})
    nxt = lambda t: next((u for u in times if u > t + 1e-6), duration)
    bd = B.Board(seed)
    bottoms: dict[tuple, float] = {}  # (band, column) -> lowest y written
    title_done = False
    heads: set[int] = set()  # bands whose first line (the question) is written
    placed: list[tuple] = []  # (band, authored y, (x0, y0, x1, y1)) of each written text
    groups: dict[float, list] = {}
    for p in prims:
        groups.setdefault(round(p.get("time", 0), 3), []).append(p)
    # Write big when a patch has room (looks zoomed in): fewer lines, bigger hand.
    per_band: dict[int, int] = {}
    for p in prims:
        if p["primitive"] == "text":
            k = int(p.get("position", {}).get("y", 0) // 1)
            per_band[k] = per_band.get(k, 0) + 1
    texts_in: dict[int, list] = {}
    for p in prims:
        if p["primitive"] == "text" and len(latex_plain(p.get("latex") or p.get("text") or "")) > 6:
            texts_in.setdefault(int(p.get("position", {}).get("y", 0) // 1), []).append(latex_plain(p.get("latex") or p.get("text") or ""))
    sizes: dict[int, float] = {}
    # In portrait there is no room beside a drawing: text Manim put to the right of
    # one is written full width under it instead.
    geo_bottom: dict[int, float] = {}
    for p in prims:
        if p["primitive"] == "line":
            k = int(min(p["from"]["y"], p["to"]["y"]) // 1)
            yb = max(geo(p["from"]["x"], p["from"]["y"])[1], geo(p["to"]["x"], p["to"]["y"])[1])
            geo_bottom[k] = max(geo_bottom.get(k, -1e9), yb + 16)

    def big(k: int) -> float:
        """Largest hand that still fits the whole patch in the content area."""
        if k not in sizes:
            h = 32.0 if per_band.get(k, 0) <= 2 else 26.0 if per_band.get(k, 0) <= 4 else 22.0
            while h > 15 and sum(len(wrap(bd, t, h, W - 2 * MARGIN - TEXT_RIGHT)) * h * 1.4 + h * .5 for t in texts_in.get(k, [])) > (BOT - TOP) * .92:
                h -= 1
            sizes[k] = h
        return sizes[k]
    for t, ps in groups.items():
        gap_s = nxt(t) - t
        window = max(.05, gap_s - min(.15, gap_s * .25))
        strokes = []
        for p in ps:
            kind = p["primitive"]
            if kind == "text":
                txt = latex_plain(p.get("latex") or p.get("text") or "")
                if not txt:
                    continue
                pos = p.get("position", {})
                band = int(pos.get("y", 0) // 1)
                if not title_done and band == 0:
                    # The title stays digital: big in the middle, then a small header.
                    bd.labels.append(B.Label(txt, 0, H * .30, 34, t, t + 2.2, screen=True))
                    bd.labels.append(B.Label(txt, MARGIN, TOP - 30, 14, t + 2.2, 1e9, center=False, color=(200, 205, 215), screen=True))
                    title_done = True
                    continue
                xn = pos.get("x", 0)
                bx, _ = band_origin(band)
                if len(txt) <= 6:  # a label beside a drawing keeps its authored spot
                    _, wy = geo(xn, pos.get("y", 0))
                    st, _ = bd.write(txt, bx + max(MARGIN, xn * W - bd.text_width(txt, 20) / 2), wy + 8, 20, B.PINK)
                    strokes += st
                    continue
                col = 1 if xn >= .45 else 0
                under = col == 1 and band in geo_bottom
                if under:
                    col = 0
                left = MARGIN if col == 0 else max(MARGIN, xn * W)
                maxw = W - MARGIN - left - TEXT_RIGHT
                head = band not in heads
                heads.add(band)
                colour = B.YELLOW if head else B.CHALK
                h = big(band)
                while h > 14 and len(wrap(bd, txt, h, maxw)) > (3 if h > 24 else 2):  # never bigger than the patch allows
                    h -= 1
                lines = wrap(bd, txt, h, maxw)
                _, wy = to_world(xn, pos.get("y", 0))
                y = max(wy + h, bottoms.get((band, col), -1e9) + h * 1.35)
                if under:
                    y = max(y, geo_bottom[band] + h)
                x1, y0 = bx + left, y - h
                n0 = len(strokes)
                for ln in lines:
                    st, ex = bd.write(ln, bx + left, y, h, colour)
                    strokes += st
                    x1 = max(x1, ex)
                    bottoms[(band, col)] = y + h * .3
                    y += h * 1.4
                placed.append((band, pos.get("y", 0), (bx + left, y0, x1, y - h * 1.4 + h * .35), strokes[n0:], {"wrong": False}))
            elif kind == "line":
                a = geo(p["from"]["x"], p["from"]["y"])
                b = geo(p["to"]["x"], p["to"]["y"])
                hit = struck(placed, p) if len([q for q in ps if q["primitive"] == "line"]) == 1 else None
                if hit:  # a line crossing a just-written line of text: that working is WRONG
                    x0, y0, x1, y1 = hit[2]
                    for st in hit[3]:
                        st.color = B.RED
                    hit[4]["wrong"] = True
                    strokes += bd.line([(x0 - 4, y1 + 2), (x1 + 4, y0 - 2)], B.RED, 3)
                    strokes += cross(bd, x1 + 14, (y0 + y1) / 2)
                else:
                    strokes += bd.line([a, b], B.CHALK, 2.4, passes=2)
            elif kind == "rect":
                wn, hn = p.get("width", 0), p.get("height", 0)
                if wn >= .99 and hn >= .99:
                    continue  # the scene's camera frame, not content
                ry = p["position"]["y"]
                near = [q for q in placed if q[0] == int(ry // 1)]
                colour, mark = B.GREEN, tick
                if near:  # Manim's SurroundingRectangle: box the text it surrounds, where it landed
                    q = min(near, key=lambda q: abs(q[1] - ry))
                    if q[4]["wrong"]:
                        colour, mark = B.RED, cross
                    x0, y0, x1, y1 = q[2]
                    x0, y0, x1, y1 = x0 - 8, y0 - 8, x1 + 8, y1 + 8
                else:
                    cx, cy = to_world(p["position"]["x"], ry)
                    hw, hh = min(W / 2 - 20, wn * W / 2 + 6), max(14, hn * (BOT - TOP) / 2 + 8)
                    x0, y0, x1, y1 = cx - hw, cy - hh, cx + hw, cy + hh
                strokes += bd.line([(x0, y0), (x1, y0 - 1), (x1 - 1, y1), (x0 - 1, y1 + 1), (x0 + 2, y0 + 1)], colour, 2.4, passes=3)
                strokes += mark(bd, x1 + 14, (y0 + y1) / 2)
                kb = int(ry // 1)
                bottoms[(kb, 0)] = max(bottoms.get((kb, 0), -1e9), y1 + 8)  # next line starts below the box
            elif kind == "circle":
                cx, cy = to_world(p["position"]["x"], p["position"]["y"])
                r = max(6, float(p.get("radius", .05)) * W)
                strokes += bd.line([(cx + r * __import__("math").cos(k / 40 * 6.2832), cy + r * __import__("math").sin(k / 40 * 6.2832)) for k in range(41)], B.CHALK, 2.2, passes=2)
            elif kind == "dot":
                cx, cy = to_world(p["position"]["x"], p["position"]["y"])
                strokes += bd.line([(cx - 2, cy), (cx + 2, cy + 1)], B.CHALK, 5)
        if strokes:
            band = int(ps[0].get("position", ps[0].get("from", {})).get("y", 0) // 1)
            for st in strokes:
                st.band = band
            bd.add(strokes, t, window)
    return bd, cams, duration


def tick(bd: B.Board, x: float, y: float) -> list:
    """Green tick beside a boxed (correct) answer."""
    return bd.line([(x, y), (x + 6, y + 8), (x + 18, y - 12)], B.GREEN, 3)


def cross(bd: B.Board, x: float, y: float) -> list:
    """Red cross beside wrong working."""
    return bd.line([(x, y - 8), (x + 14, y + 8)], B.RED, 3) + bd.line([(x + 14, y - 8), (x, y + 8)], B.RED, 3)


def struck(placed: list, p: dict):
    """The written text a lone line strikes through (Manim's strike()), if any."""
    fy, ty = p["from"]["y"], p["to"]["y"]
    band = int(min(fy, ty) // 1)
    cands = [q for q in placed if q[0] == band and abs(q[1] - (fy + ty) / 2) < .08
             and abs(fy - ty) < .2 and abs(p["from"]["x"] - p["to"]["x"]) > .3]
    return min(cands, key=lambda q: abs(q[1] - (fy + ty) / 2)) if cands else None


def camera_fn(cams: list):
    ease = lambda u: u * u * (3 - 2 * u)

    def top_at(t: float) -> tuple[float, float]:
        x = y = 0.0
        for c in cams:
            if t < c["time"]:
                break
            dx, dy = band_origin(int(float(c["target"].get("y", .5)) // 1))
            u = min(1.0, (t - c["time"]) / PAN_S)
            x, y = (x + (dx - x) * ease(u), y + (dy - y) * ease(u)) if u < 1 else (dx, dy)
        return x, y
    return top_at


def band_fn(cams: list):
    """The band the camera is on (or heading to): earlier patches show dimmed."""
    def band_at(t: float) -> int:
        k = 0
        for c in cams:
            if t >= c["time"]:
                k = int(float(c["target"].get("y", .5)) // 1)
        return k
    return band_at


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
    bd, cams, duration = build(anim)
    frames = bd.render(folder / "preview.gif", (W, H), duration + 1.5, fps, camera_fn(cams), B.phone_chrome,
                       max_seconds=max_seconds, active_band=band_fn(cams))
    meta = {"export_sha256": sha, "clock": "audio" if audio_seconds else "scene", "duration_seconds": round(duration, 2),
            "fps": fps, "frames": frames, "size": [W, H], "renderer": "factory/lesson_preview v2"}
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
