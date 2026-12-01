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
"""Board drawing kit for lesson and reel previews: handwriting (Hershey single-line
font), sketchy multi-pass strokes, chalk grain, and frame writing.

A board is a list of timed strokes in world pixels. `Board.render()` plays them
through a camera that pans across the sheet in any direction and writes a GIF.
"""
from __future__ import annotations

import math
import random
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from HersheyFonts import HersheyFonts

CHALK = (238, 238, 230)
YELLOW = (245, 215, 110)
GREEN = (150, 215, 140)
PINK = (240, 150, 150)
BLUE = (140, 190, 240)
RED = (240, 100, 95)
BOARD = (30, 34, 42)

_FONT = HersheyFonts()
_FONT.load_default_font("futural")
_SANS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]


def sans(size: float) -> ImageFont.ImageFont:
    for p in _SANS:
        if Path(p).is_file():
            return ImageFont.truetype(p, max(1, int(size)))
    return ImageFont.load_default()


def densify(pts, step=2.0):
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return out


@dataclass
class Stroke:
    pts: list
    color: tuple
    width: float
    start: float = 0.0
    end: float = 0.0
    kind: str = "w"  # w = writing, d = drawing
    band: int = 0  # which patch of the sheet it belongs to


@dataclass
class Label:
    """Typed (digital) text, e.g. the lesson title. Shown from `start`."""
    text: str
    x: float
    y: float
    size: float
    start: float
    end: float = 1e9
    center: bool = True
    color: tuple = (255, 255, 255)
    screen: bool = False  # True: fixed to the screen, not the board


class Board:
    def __init__(self, seed: int = 5):
        self.rng = random.Random(seed)
        self.items: list[list[Stroke]] = []  # groups, each written in one go
        self.labels: list[Label] = []

    # ---- building -------------------------------------------------------
    def _wob(self, p, amt=0.5):
        ph = self.rng.uniform(0, 9)
        return [(x + amt * math.sin(i * .05 + ph), y + amt * math.cos(i * .065 + ph)) for i, (x, y) in enumerate(p)]

    def line(self, pts, color=CHALK, width=2.4, passes=1) -> list[Stroke]:
        out = [Stroke(self._wob(densify(pts)), color, width, kind="d")]
        for _ in range(passes - 1):
            dx, dy = self.rng.uniform(-2, 2), self.rng.uniform(-2, 2)
            faded = tuple(int(v * .75 + b * .25) for v, b in zip(color, BOARD))
            out.append(Stroke(self._wob(densify([(x + dx, y + dy) for x, y in pts])), faded, max(1, width - .7), kind="d"))
        return out

    def text_width(self, s: str, h: float) -> float:
        _FONT.normalize_rendering(h)
        w = 0.0
        for ch in s:
            if ch == " ":
                w += h * .42
                continue
            xs = [px for st in _FONT.strokes_for_text(ch) for px, _ in st]
            w += (max(xs) - min(xs) + h * .2) if xs else h * .4
        return w

    def write(self, s: str, x: float, y: float, h: float, color=CHALK, width=2.2) -> tuple[list[Stroke], float]:
        """Handwrite `s` with baseline at y. Returns (strokes, end x)."""
        rng, out, cx = self.rng, [], x
        drift = rng.uniform(-.02, .02)
        for ch in s:
            if ch == " ":
                cx += h * .42
                continue
            if ch == "°":
                r = h * .13
                out.append(Stroke(densify([(cx + r + r * math.cos(t / 10 * math.tau), y - h * .85 + r * math.sin(t / 10 * math.tau)) for t in range(11)]), color, width * .8))
                cx += h * .38
                continue
            _FONT.normalize_rendering(h * rng.uniform(.95, 1.05))
            sts = list(_FONT.strokes_for_text(ch))
            if not sts:
                cx += h * .4
                continue
            xs = [px for st in sts for px, _ in st]
            mn, mx = min(xs), max(xs)
            rot = math.radians(rng.uniform(-3, 3))
            sl = .1 + rng.uniform(-.04, .04)
            by = y + (cx - x) * drift + rng.uniform(-.8, .8)
            for st in sts:
                pts = []
                for px, py in st:
                    px = px - mn + py * sl
                    pts.append((cx + px * math.cos(rot) - py * math.sin(rot), by - (px * math.sin(rot) + py * math.cos(rot))))
                out.append(Stroke(self._wob(densify(pts), .35), color, width))
            cx += (mx - mn) + h * rng.uniform(.16, .24)
        return out, cx

    def add(self, strokes: list[Stroke], start: float, window: float | None = None, speed: float = 1.0):
        """Schedule a group to be written from `start`. Natural human pace; squeezed
        into `window` seconds if given, so it never runs past the next event."""
        durs, gaps = [], []
        for s in strokes:
            l = sum(math.dist(a, b) for a, b in zip(s.pts, s.pts[1:]))
            durs.append(((0.03 + l / 600) if s.kind == "w" else (0.06 + l / 800)) / speed)
            gaps.append(0.03 / speed)
        total = sum(durs) + sum(gaps)
        k = min(1.0, window / total) if window and total > 0 else 1.0
        t = start
        for s, d, g in zip(strokes, durs, gaps):
            s.start, s.end = t, t + d * k
            t = s.end + g * k
        self.items.append(strokes)
        return t

    # ---- rendering ------------------------------------------------------
    def render(self, out_gif: Path, size=(390, 844), duration=10.0, fps=8, camera=None,
               chrome=None, ss=2, max_seconds=None, gif_width=None, active_band=None, dim=.3):
        """camera(t) -> world (x, y) of the screen's top-left (a bare number means y, x=0).
        chrome(draw, ss, W, H) draws fixed overlays."""
        W, H = size
        camera = camera or (lambda t: 0.0)
        strokes = sorted((s for g in self.items for s in g), key=lambda s: s.start)
        xs = [x for s in strokes for x, _ in s.pts] or [0]
        ys = [y for s in strokes for _, y in s.pts] or [0]
        ox, oy = min(0, min(xs)) - 40, min(0, min(ys)) - 40  # world origin of the stroke canvas
        wsize = (int((max(W, max(xs)) - ox + 40) * ss), int((max(H, max(ys)) - oy + 40) * ss))
        worlds: dict[tuple, Image.Image] = {}
        rs = np.random.RandomState(1).rand(H * ss, W * ss)
        grain = np.array(Image.fromarray((np.clip(.5 + rs * .7, 0, 1) * 255).astype("uint8"))
                         .filter(ImageFilter.GaussianBlur(.6))) / 255.
        ease = lambda u: u * u * (3 - 2 * u)
        n = int(min(duration, max_seconds or duration) * fps) + 1
        tmp = Path(tempfile.mkdtemp())
        done = 0
        try:
            for f in range(n):
                t = f / fps
                while done < len(strokes) and strokes[done].end <= t:
                    s = strokes[done]
                    m = worlds.setdefault((s.color, s.band), Image.new("L", wsize, 0))
                    ImageDraw.Draw(m).line([((x - ox) * ss, (y - oy) * ss) for x, y in s.pts], fill=255, width=int(s.width * ss), joint="curve")
                    done += 1
                cam = camera(t)
                cx, cy = cam if isinstance(cam, tuple) else (0.0, cam)
                left, top = int((cx - ox) * ss), int((cy - oy) * ss)
                im = Image.new("RGB", (W * ss, H * ss), BOARD)
                masks = {}
                ab = active_band(t) if active_band else None
                for (c, band), m in worlds.items():
                    if ab is not None and band != ab:  # earlier work: still there, dimmed
                        c = tuple(int(b + (v - b) * dim) for v, b in zip(c, BOARD))
                    crop = m.crop((left, top, left + W * ss, top + H * ss))
                    masks[c] = crop if c not in masks else Image.fromarray(np.maximum(np.array(masks[c]), np.array(crop)))
                for s in strokes[done:]:
                    if s.start > t:
                        break
                    u = ease((t - s.start) / max(1e-6, s.end - s.start))
                    q = [((x - cx) * ss, (y - cy) * ss) for x, y in s.pts[:max(2, int(len(s.pts) * u) + 1)]]
                    m = masks.setdefault(s.color, Image.new("L", (W * ss, H * ss), 0))
                    ImageDraw.Draw(m).line(q, fill=255, width=int(s.width * ss), joint="curve")
                for c, m in masks.items():
                    mm = Image.fromarray((np.array(m) * grain).astype("uint8"))
                    im.paste(Image.new("RGB", im.size, c), (0, 0), mm)
                d = ImageDraw.Draw(im)
                for lb in self.labels:
                    if lb.start <= t < lb.end:
                        ft = sans(lb.size * ss)
                        y = lb.y if lb.screen else lb.y - cy
                        for i, ln in enumerate(wrap_px(d, lb.text, ft, (W - 2 * max(16, lb.x)) * ss)):
                            tw = d.textlength(ln, font=ft)
                            x = (W * ss - tw) / 2 if lb.center else (lb.x if lb.screen else lb.x - cx) * ss
                            d.text((x, (y + i * lb.size * 1.25) * ss), ln, font=ft, fill=lb.color)
                if chrome:
                    chrome(d, ss, W, H)
                im.resize((W, H), Image.LANCZOS).save(tmp / f"{f:06d}.png")
            write_gif(tmp, out_gif, fps, gif_width or W)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        return n


def wrap_px(d, text, font, maxw):
    """Wrap typed text to a pixel width (titles never run off screen)."""
    out = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            n = (cur + " " + w).strip()
            if cur and d.textlength(n, font=font) > maxw:
                out.append(cur)
                cur = w
            else:
                cur = n
        out.append(cur)
    return out


def arrow(bd, tip, tail, color, width=2.4):
    """A hand-drawn attention arrow from tail to tip."""
    import math as _m
    a = _m.atan2(tip[1] - tail[1], tip[0] - tail[0])
    head = [(tip[0] - 12 * _m.cos(a + s), tip[1] - 12 * _m.sin(a + s)) for s in (.5, -.5)]
    mid = ((tip[0] + tail[0]) / 2, (tip[1] + tail[1]) / 2 - 6)
    curve = [(tail[0] + (mid[0] - tail[0]) * u * 2, tail[1] + (mid[1] - tail[1]) * u * 2) if u < .5 else
             (mid[0] + (tip[0] - mid[0]) * (u - .5) * 2, mid[1] + (tip[1] - mid[1]) * (u - .5) * 2) for u in [i / 12 for i in range(13)]]
    return bd.line(curve, color, width) + bd.line([head[0], tip, head[1]], color, width)


def write_gif(frames_dir: Path, out_gif: Path, fps: int, width: int):
    out_gif.parent.mkdir(parents=True, exist_ok=True)
    vf = f"scale={width}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=48:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(frames_dir / "%06d.png"),
                    "-vf", vf, str(out_gif)], check=True)


def phone_chrome(d, ss, W, H):
    """Placeholders where the lesson player has its tutor tile and controls."""
    d.rounded_rectangle(((W - 68) * ss, 52 * ss, (W - 12) * ss, 108 * ss), 12 * ss, fill=(60, 66, 80))
    d.rounded_rectangle((12 * ss, (H - 120) * ss, (W - 12) * ss, (H - 30) * ss), 18 * ss, fill=(44, 48, 58))
