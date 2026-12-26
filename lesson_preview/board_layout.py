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
"""The board's layout rules, live: the reference the Dart player mirrors line for line
(lms/dart/lib/src/common/controllers/board_layout.dart in RokctAI/agent).

Only what a live player knows is used: each primitive is laid out when it
arrives, from what is already on the board. No peeking at later events, so the
preview and the app can never disagree. Change a rule here, change it there.

Design space: 390 wide, 390 * H / W tall (the painter scales by W / 390).
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

DESIGN_W = 390.0
MARGIN = 16.0
TEXT_RIGHT = 44.0       # keep text clear of the next patch's peek
GEO_DROP = 40.0         # drawings sit a little lower, clear of the question line
STEP_X_F = .9           # patch step, as a share of the screen width
STEP_Y_F = .6635        # ... and of the screen height (560 on 390x844)
PAN_MS = 1600
TITLE_BIG_MS = 2200
MAX_ITEM_S = 2.5        # one event's writing never takes longer than this

CHALK = (238, 238, 230)
YELLOW = (245, 215, 110)
GREEN = (150, 215, 140)
PINK = (240, 150, 150)
BLUE = (140, 190, 240)
RED = (240, 100, 95)
BOARD = (30, 34, 42)

GLYPHS = json.loads((Path(__file__).resolve().parent / "glyphs_futural.json").read_text())["glyphs"]
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]


class Lcg:
    """Tiny deterministic random (same numbers in Dart)."""
    def __init__(self, seed: int):
        self.s = seed & 0x7FFFFFFF

    def next(self) -> float:
        self.s = (self.s * 1103515245 + 12345) & 0x7FFFFFFF
        return self.s / 2147483648.0

    def uniform(self, a: float, b: float) -> float:
        return a + (b - a) * self.next()


def walk(n: int = 64, seed: int = 11) -> list[tuple[int, int]]:
    """Patch cells: every move turns 90 degrees or more, never onto earlier work,
    preferring fresh spots near the start (one board)."""
    rng, cells, last = Lcg(seed), [(0, 0)], None
    for _ in range(n - 1):
        x, y = cells[-1]
        turn = [d for d in DIRS if last is None or d[0] * last[0] + d[1] * last[1] <= 0]
        opts = [d for d in turn if (x + d[0], y + d[1]) not in cells] or turn
        scored = [(abs(x + d[0]) + abs(y + d[1]) + rng.next() * 1.5, i, d) for i, d in enumerate(opts)]
        d = min(scored)[2]
        cells.append((x + d[0], y + d[1]))
        last = d
    return cells


WALK = walk()


_FN = r"\\(?:sin|cos|tan|log|ln|lim)(?![a-zA-Z])"
_WORD = re.compile("\x01[^\x02]*\x02")  # \text{...}: words, not letters multiplied


def _needs_brackets(x: str, below: bool) -> bool:
    """Would `x` read wrongly beside a one-line "/"? A sum or another fraction
    always does; below the line so do a product and a minus sign."""
    if re.search(r"\s[+\-−]\s", " ".join(_WORD.findall(x))):
        return True
    x = _WORD.sub("\x01", x).replace("\\,", "").strip()
    flat = x
    for _ in range(4):
        flat = re.sub(r"\([^()]*\)", "()", flat)
    if "/" in flat or re.search(r"[^\s^][ ]*(?:[+\-−]|\\pm(?![a-zA-Z]))", flat):
        return True
    if not below:
        return False
    if re.match(r"[+\-−]", flat):
        return True
    flat = re.sub(_FN, "F ", flat)
    return bool(re.search(r"\\(?:times|cdot|div)(?![a-zA-Z])|[0-9)][ ]*[a-zA-Z(\\\x01]|[a-z][ ]*[a-z\\]"
                          r"|(?<![a-zA-Z])[a-ei-zA-Z]\(|\\[a-zA-Z]+[ ]*[a-zA-Z0-9(\\]", flat))


def _fraction(m: re.Match) -> str:
    """A stacked fraction on one line: brackets wherever the stack kept things together."""
    top, low = m[1].strip(), m[2].strip()
    before, after = m.string[:m.start()], m.string[m.end():]
    out = (f"({top})" if _needs_brackets(top, False) else top) + "/" + (f"({low})" if _needs_brackets(low, True) else low)
    if re.search(r"[0-9]$", before) and re.fullmatch(r"[0-9]+/[0-9]+", out):  # 2 1/2
        return " " + out
    if re.search(r"\\div\s*$", before) or re.match(r"\s*\\div(?![a-zA-Z])", after):
        return f" ({out})"  # 12 / (1/2), not 12 / 1/2
    command = re.search(r"\\[a-zA-Z]+$", before)
    if (not command and re.search(r"[0-9a-zA-Z)^]$", before)) or re.match(
            r"[0-9a-zA-Z(^]|\\(?:sqrt|pi|theta|sin|cos|tan|log|left|[dt]?frac)(?![a-zA-Z])", after):
        out = f"({out})"  # (1/3)x, not 1/3x
    return " " + out if command else out


def _power(m: re.Match) -> str:
    x = m[1].replace("\\,", "").strip()
    if x in ("th", "st", "nd", "rd"):
        return x
    return f"^{x}" if re.fullmatch("[+\\-−]?[0-9a-zA-Z]*[+\\-−]?|\\*|\x01[^\x02]*\x02", x) else f"^({x})"


def latex_plain(s: str) -> str:
    """Tex/MathTex source -> plain board text (single-line handwriting)."""
    s = s.replace("$", "").replace("{,}", ",")
    s = re.sub(r"\\text\{([^}]*)\}", "\x01\\1\x02", s)
    s = s.replace("^{\\circ}", "°").replace("^\\circ", "°")
    for _ in range(6):
        s = re.sub(r"\^\{([^{}]*)\}", _power, s)
        s = re.sub(r"_\{([^{}]*)\}", r"_\1", s)
        s = re.sub(r"\\(?:mathrm|mathbf)\{([^{}]*)\}", "\x01\\1\x02", s)
        s = re.sub(r"\\sqrt\{([^{}]*)\}", r"sqrt(\1)", s)
        s = re.sub(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", _fraction, s)
    s = s.replace("\x01", "").replace("\x02", "")
    for k, v in [(r"\times", "x"), (r"\div", "/"), (r"\theta", "theta"), (r"\pi", "pi"), (r"\cdot", "."),
                 (r"\quad", "   "), (r"\;", " "), (r"\,", " "), (r"\!", ""), (r"\leq", "<="), (r"\geq", ">="),
                 (r"\neq", "!="), (r"\approx", "~"), (r"\pm", "+/-"), (r"\left", ""), (r"\right", "")]:
        s = s.replace(k, v)
    s = re.sub(r"\\([a-zA-Z]+)", r"\1", s)
    s = s.replace("{", "").replace("}", "").replace("_", "")
    s = re.sub(r"\^(?=[+\-−](?![0-9a-zA-Z(])|\*)", "", s)  # a charge or a star, not a power
    for k, v in [("−", "-"), ("²", "^2"), ("³", "^3"), ("←", "<-"), ("→", "->"), ("≤", "<="), ("≥", ">="),
                 ("≠", "!="), ("×", "x"), ("√", "sqrt"), ("“", '"'), ("”", '"'), ("‘", "'"), ("’", "'"),
                 ("—", "-"), ("–", "-")]:
        s = s.replace(k, v)
    return re.sub(r"\s+", " ", s).strip()


def text_width(s: str, h: float) -> float:
    w = 0.0
    for ch in s:
        if ch == " ":
            w += h * .42
        elif ch == "°":
            w += h * .38
        else:
            g = GLYPHS.get(ch)
            w += ((g["max"] - g["min"]) * h / 100 + h * .2) if g and g["strokes"] else h * .4
    return w


def wrap(s: str, h: float, maxw: float) -> list[str]:
    lines, cur = [], ""
    for word in s.split(" "):
        n = (cur + " " + word).strip()
        if cur and text_width(n, h) > maxw:
            lines.append(cur)
            cur = word
        else:
            cur = n
    return lines + [cur] if cur else lines


def densify(pts, step=2.0):
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return out


class Stroke:
    __slots__ = ("pts", "color", "width", "kind", "band", "start", "end")

    def __init__(self, pts, color, width, kind="w", band=0):
        self.pts, self.color, self.width, self.kind, self.band = pts, color, width, kind, band
        self.start = self.end = 0.0


class Layout:
    """Feed primitives in time order with add(); read items / title / camera."""

    def __init__(self, width: float = 390, height: float = 844):
        self.W = DESIGN_W
        self.H = DESIGN_W * height / width
        self.top, self.bot = .14 * self.H, .68 * self.H
        self.step_x, self.step_y = round(self.W * STEP_X_F), round(self.H * STEP_Y_F)
        self.items: list[list[Stroke]] = []   # one group per event, timed
        self.title: tuple[str, float] | None = None
        self.cams: list[tuple[float, int]] = []  # (time, band)
        self.bottoms: dict[tuple, float] = {}
        self.heads: set[int] = set()
        self.placed: list[list] = []  # [band, authored y, bbox, strokes, wrong]
        self.geo_bottom: dict[int, float] = {}
        self.rng = Lcg(5)

    # ---- geometry --------------------------------------------------------
    def band_origin(self, k: int) -> tuple[float, float]:
        cx, cy = WALK[max(0, k) % len(WALK)]
        return cx * self.step_x, cy * self.step_y

    def to_world(self, x: float, y: float) -> tuple[float, float]:
        band = math.floor(y)
        bx, by = self.band_origin(band)
        return bx + x * self.W, by + self.top + (y - band) * (self.bot - self.top)

    def geo(self, x, y):
        wx, wy = self.to_world(x, y)
        return wx, wy + GEO_DROP

    # ---- drawing helpers -------------------------------------------------
    def _wob(self, p, amt=.5):
        ph = self.rng.uniform(0, 9)
        return [(x + amt * math.sin(i * .05 + ph), y + amt * math.cos(i * .065 + ph)) for i, (x, y) in enumerate(p)]

    def line(self, pts, color, width=2.4, passes=1, band=0):
        out = [Stroke(self._wob(densify(pts)), color, width, "d", band)]
        for _ in range(passes - 1):
            dx, dy = self.rng.uniform(-2, 2), self.rng.uniform(-2, 2)
            faded = tuple(int(v * .75 + b * .25) for v, b in zip(color, BOARD))
            out.append(Stroke(self._wob(densify([(x + dx, y + dy) for x, y in pts])), faded, max(1, width - .7), "d", band))
        return out

    def write(self, s, x, y, h, color, width=2.2, band=0):
        rng, out, cx = self.rng, [], x
        drift = rng.uniform(-.02, .02)
        for ch in s:
            if ch == " ":
                cx += h * .42
                continue
            if ch == "°":
                r = h * .13
                out.append(Stroke(densify([(cx + r + r * math.cos(t / 10 * math.tau), y - h * .85 + r * math.sin(t / 10 * math.tau)) for t in range(11)]), color, width * .8, "w", band))
                cx += h * .38
                continue
            g = GLYPHS.get(ch)
            if not g or not g["strokes"]:
                cx += h * .4
                continue
            k = h / 100 * rng.uniform(.95, 1.05)
            rot = math.radians(rng.uniform(-3, 3))
            sl = .1 + rng.uniform(-.04, .04)
            by = y + (cx - x) * drift + rng.uniform(-.8, .8)
            for st in g["strokes"]:
                pts = []
                for px, py in st:
                    px, py = (px - g["min"]) * k, py * k
                    px += py * sl
                    pts.append((cx + px * math.cos(rot) - py * math.sin(rot), by - (px * math.sin(rot) + py * math.cos(rot))))
                out.append(Stroke(self._wob(densify(pts), .35), color, width, "w", band))
            cx += (g["max"] - g["min"]) * k + h * rng.uniform(.16, .24)
        return out, cx

    def tick(self, x, y, band):
        return self.line([(x, y), (x + 6, y + 8), (x + 18, y - 12)], GREEN, 3, band=band)

    def cross(self, x, y, band):
        return self.line([(x, y - 8), (x + 14, y + 8)], RED, 3, band=band) + self.line([(x + 14, y - 8), (x, y + 8)], RED, 3, band=band)

    # ---- the live rules --------------------------------------------------
    def schedule(self, strokes, start):
        durs = []
        for s in strokes:
            l = sum(math.dist(a, b) for a, b in zip(s.pts, s.pts[1:]))
            durs.append((0.03 + l / 600) if s.kind == "w" else (0.06 + l / 800))
        total = sum(durs) + .03 * len(durs)
        k = min(1.0, MAX_ITEM_S / total) if total > 0 else 1.0
        t = start
        for s, d in zip(strokes, durs):
            s.start, s.end = t, t + d * k
            t = s.end + .03 * k
        self.items.append(strokes)

    def size_for(self, txt: str, maxw: float) -> float:
        """Big when the line is short (looks zoomed in); shrink to fit."""
        h = 30.0 if len(txt) <= 12 else 26.0 if len(txt) <= 24 else 22.0
        while h > 14 and len(wrap(txt, h, maxw)) > (3 if h > 24 else 2):
            h -= 1
        return h

    def add_group(self, ps: list[dict], t: float):
        for p in ps:
            self.place(p, t)

    def place(self, p: dict, t: float):
        """One primitive arrives at time t (the app calls this from renderPrimitive)."""
        strokes = self.add(p, t)
        if strokes:
            self.schedule(strokes, t)

    def add(self, p: dict, t: float) -> list[Stroke]:
        kind = p.get("primitive")
        if kind in ("camera_move", "band_start"):
            tgt = p.get("target") or {}
            y = tgt.get("y", p.get("band"))
            if y is not None:
                self.cams.append((t, math.floor(float(y))))
            return []
        if kind == "text":
            return self._text(p, t)
        if kind == "line":
            return self._line(p)
        if kind == "rect":
            return self._rect(p)
        if kind == "circle":
            band = math.floor(p["position"]["y"])
            cx, cy = self.geo(p["position"]["x"], p["position"]["y"])
            r = max(6, float(p.get("radius", .05)) * self.W)
            return self.line([(cx + r * math.cos(k / 40 * math.tau), cy + r * math.sin(k / 40 * math.tau)) for k in range(41)], CHALK, 2.2, 2, band)
        if kind == "dot":
            band = math.floor(p["position"]["y"])
            cx, cy = self.geo(p["position"]["x"], p["position"]["y"])
            return self.line([(cx - 2, cy), (cx + 2, cy + 1)], CHALK, 5, band=band)
        return []

    def _text(self, p, t):
        txt = latex_plain(p.get("latex") or p.get("text") or "")
        if not txt:
            return []
        pos = p.get("position", {})
        yn, xn = float(pos.get("y", 0)), float(pos.get("x", 0))
        band = math.floor(yn)
        if self.title is None and band == 0:
            self.title = (txt, t)  # typed: big in the middle, then a small header
            return []
        bx, _ = self.band_origin(band)
        if len(txt) <= 6:  # a label beside a drawing keeps its authored spot
            _, wy = self.geo(xn, yn)
            st, _ = self.write(txt, bx + max(MARGIN, xn * self.W - text_width(txt, 20) / 2), wy + 8, 20, PINK, band=band)
            return st
        col = 1 if xn >= .45 else 0
        under = col == 1 and band in self.geo_bottom  # no room beside a drawing in portrait
        if under:
            col = 0
        left = MARGIN if col == 0 else max(MARGIN, xn * self.W)
        maxw = self.W - MARGIN - left - TEXT_RIGHT
        colour = YELLOW if band not in self.heads else CHALK
        self.heads.add(band)
        h = self.size_for(txt, maxw)
        lines = wrap(txt, h, maxw)
        _, wy = self.to_world(xn, yn)
        y = max(wy + h, self.bottoms.get((band, col), -1e9) + h * 1.35)
        if under:
            y = max(y, self.geo_bottom[band] + h)
        out, x1, y0 = [], bx + left, y - h
        for ln in lines:
            st, ex = self.write(ln, bx + left, y, h, colour, band=band)
            out += st
            x1 = max(x1, ex)
            self.bottoms[(band, col)] = y + h * .3
            y += h * 1.4
        self.placed.append([band, yn, (bx + left, y0, x1, y - h * 1.4 + h * .35), out, False])
        return out

    def _line(self, p):
        band = math.floor(min(p["from"]["y"], p["to"]["y"]))
        a = self.geo(p["from"]["x"], p["from"]["y"])
        b = self.geo(p["to"]["x"], p["to"]["y"])
        hit = self._struck(p)
        if hit:  # a lone line through just-written text (Manim's strike): that working is WRONG
            x0, y0, x1, y1 = hit[2]
            for st in hit[3]:
                st.color = RED
            hit[4] = True
            return self.line([(x0 - 4, y1 + 2), (x1 + 4, y0 - 2)], RED, 3, band=band) + self.cross(x1 + 14, (y0 + y1) / 2, band)
        self.geo_bottom[band] = max(self.geo_bottom.get(band, -1e9), max(a[1], b[1]) + 16)
        return self.line([a, b], CHALK, 2.4, 2, band)

    def _struck(self, p):
        fy, ty = p["from"]["y"], p["to"]["y"]
        band = math.floor(min(fy, ty))
        mid = (fy + ty) / 2
        if not (abs(fy - ty) < .2 and abs(p["from"]["x"] - p["to"]["x"]) > .3):
            return None
        cands = [q for q in self.placed if q[0] == band and abs(q[1] - mid) < .08]
        return min(cands, key=lambda q: abs(q[1] - mid)) if cands else None

    def _rect(self, p):
        wn, hn = p.get("width", 0), p.get("height", 0)
        if wn >= .99 and hn >= .99:
            return []  # the scene's camera frame, not content
        ry = p["position"]["y"]
        band = math.floor(ry)
        near = [q for q in self.placed if q[0] == band]
        wrong = False
        if near:  # SurroundingRectangle: box the text where it landed
            q = min(near, key=lambda q: abs(q[1] - ry))
            wrong = q[4]
            x0, y0, x1, y1 = q[2]
            x0, y0, x1, y1 = x0 - 8, y0 - 8, x1 + 8, y1 + 8
        else:
            cx, cy = self.to_world(p["position"]["x"], ry)
            hw, hh = min(self.W / 2 - 20, wn * self.W / 2 + 6), max(14, hn * (self.bot - self.top) / 2 + 8)
            x0, y0, x1, y1 = cx - hw, cy - hh, cx + hw, cy + hh
        colour = RED if wrong else GREEN
        out = self.line([(x0, y0), (x1, y0 - 1), (x1 - 1, y1), (x0 - 1, y1 + 1), (x0 + 2, y0 + 1)], colour, 2.4, 3, band)
        out += (self.cross if wrong else self.tick)(x1 + 14, (y0 + y1) / 2, band)
        self.bottoms[(band, 0)] = max(self.bottoms.get((band, 0), -1e9), y1 + 8)
        return out

    # ---- playback state --------------------------------------------------
    def band_at(self, t: float) -> int:
        k = 0
        for t0, b in self.cams:
            if t >= t0:
                k = b
        return k

    def camera_at(self, t: float) -> tuple[float, float]:
        ease = lambda u: u * u * (3 - 2 * u)
        x = y = 0.0
        for t0, b in self.cams:
            if t < t0:
                break
            dx, dy = self.band_origin(b)
            u = min(1.0, (t - t0) / (PAN_MS / 1000))
            x, y = (x + (dx - x) * ease(u), y + (dy - y) * ease(u)) if u < 1 else (dx, dy)
        return x, y
