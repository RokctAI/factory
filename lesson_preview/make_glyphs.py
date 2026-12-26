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
"""Adds the signs Hershey futural has no letter for (Greek, arrows, maths signs, accents) to
glyphs_futural.json, and writes the same table as Dart for the lesson player.

    pip install Hershey-Fonts
    python3 lesson_preview/make_glyphs.py --dart path/to/agent/lms/dart/lib/src/common/controllers/board_glyphs.dart

Greek is Hershey "greeks"; the signs are drawn here. Units as in the json: capitals reach 100, the
baseline is 25, small letters reach 75.
"""
import argparse
import json
import math
from pathlib import Path

JSON = Path(__file__).resolve().parent / "glyphs_futural.json"
GREEK = dict(zip("αβγδεζηικλμνξπρστυφχψω", "abcdefgijklmnpqrstuvwx")) | dict(zip("ΓΔΘΛΞΠΣΦΨΩ", "CDHKNPRUWX"))


def arc(cx, cy, rx, ry, a, b, n=16):
    return [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n)))
            for i in range(n + 1)]


def dot(x, y, r=3.5):
    return [(x, y + r), (x - r, y), (x, y - r), (x + r, y), (x, y + r)]


def wave(y, x0=10, x1=74):
    return [(x0 + (x1 - x0) * i / 16, y + 6 * math.sin(math.tau * i / 16)) for i in range(17)]


def mirror(strokes, w):
    return [[(w - x, y) for x, y in s] for s in strokes]


RIGHT = [[(5, 57), (85, 57)], [(65, 72), (85, 57), (65, 42)]]
IMPLIES = [[(5, 65), (74, 65)], [(5, 49), (74, 49)], [(62, 82), (90, 57), (62, 32)]]
UP = [[(25, 22), (25, 100)], [(10, 80), (25, 100), (40, 80)]]
LESS = [[(70, 95), (12, 68), (70, 41)], [(12, 25), (70, 25)]]
SIGNS = {
    "→": RIGHT, "←": mirror(RIGHT, 90),
    "↔": RIGHT + [[(25, 72), (5, 57), (25, 42)]],
    "⇒": IMPLIES,
    "⇔": [[(18, 65), (74, 65)], [(18, 49), (74, 49)], [(62, 82), (90, 57), (62, 32)], [(30, 82), (2, 57), (30, 32)]],
    "⇌": [[(5, 64), (85, 64), (67, 79)], [(85, 50), (5, 50), (23, 35)]],
    "↑": UP, "↓": [[(x, 122 - y) for x, y in s] for s in UP],
    "≤": LESS, "≥": mirror(LESS, 82),
    "≠": [[(10, 66), (70, 66)], [(10, 46), (70, 46)], [(56, 88), (24, 24)]],
    "≈": [wave(66), wave(46)],
    "≡": [[(10, 74), (70, 74)], [(10, 56), (70, 56)], [(10, 38), (70, 38)]],
    "≅": [wave(82), [(10, 62), (74, 62)], [(10, 44), (74, 44)]],
    "±": [[(40, 95), (40, 45)], [(12, 70), (68, 70)], [(12, 28), (68, 28)]],
    "×": [[(12, 76), (50, 36)], [(50, 76), (12, 36)]],
    "÷": [[(8, 57), (72, 57)], dot(40, 78), dot(40, 36)],
    "·": [dot(14, 56)],
    "√": [[(2, 56), (12, 62), (26, 25), (46, 106), (58, 106)]],
    "∞": [[(45 + 38 * math.cos(math.tau * i / 32), 56 + 17 * math.sin(2 * math.tau * i / 32)) for i in range(33)]],
    "∝": [arc(28, 56, 18, 17, 40, 320) + [(74, 74)], [(42, 67), (74, 38)]],
    "∈": [[(66, 84), (40, 84)] + arc(40, 56, 28, 28, 90, 270) + [(66, 28)], [(12, 56), (60, 56)]],
    "⊂": [[(70, 82), (40, 82)] + arc(40, 56, 28, 26, 90, 270) + [(70, 30)]],
    "∪": [[(10, 92), (10, 54)] + arc(36, 54, 26, 28, 180, 360) + [(62, 92)]],
    "∠": [[(62, 90), (8, 25), (72, 25)]],
    "△": [[(42, 95), (8, 25), (76, 25), (42, 95)]],
    "□": [[(10, 88), (10, 28), (70, 28), (70, 88), (10, 88)]],
    "∥": [[(22, 98), (12, 18)], [(42, 98), (32, 18)]],
    "⊥": [[(40, 92), (40, 25)], [(8, 25), (72, 25)]],
    "∴": [dot(40, 78), dot(18, 36), dot(62, 36)],
    "✓": [[(8, 54), (26, 28), (66, 98)]],
    "ℓ": [[(6, 42), (26, 62), (38, 86), (34, 100), (24, 98), (18, 76), (17, 46), (24, 27), (34, 27), (44, 40)]],
    "£": [arc(40, 80, 18, 20, 20, 180, 10) + [(24, 50), (22, 36), (10, 25), (62, 25)], [(10, 58), (48, 58)]],
    "θ": [arc(34, 62, 22, 38, 90, 450, 24), [(13, 62), (55, 62)]],
    # accents, centred on 0: drawn over the letter before them, for a small letter
    "\u0302": [[(-13, 84), (0, 98), (13, 84)]],
    "\u0304": [[(-18, 88), (18, 88)]],
    "\u0307": [dot(0, 90)],
    "\u0308": [dot(-10, 90), dot(10, 90)],
    "\u0301": [[(-5, 82), (8, 98)]],
    "\u0303": [[(-16, 86), (-8, 93), (6, 86), (15, 94)]],
    "\u0332": [[(-26, 12), (26, 12)]],
    "\u0338": [[(-26, 16), (26, 84)]],
}


def greek():
    from HersheyFonts import HersheyFonts
    font = HersheyFonts()
    font.load_default_font("greeks")
    return {ch: [[(x * 100 / 28, 25 + (9 - y) * 100 / 28) for x, y in s] for s in font.strokes_for_text(key)]
            for ch, key in GREEK.items()}


def table():
    data = json.loads(JSON.read_text(encoding="utf-8"))
    for ch, strokes in (greek() | SIGNS).items():
        xs = [x for s in strokes for x, _ in s]
        data["glyphs"][ch] = {"min": round(min(xs), 2), "max": round(max(xs), 2),
                              "strokes": [[[round(x, 2), round(y, 2)] for x, y in s] for s in strokes]}
    return data


def dart(glyphs, old: str) -> str:
    """The Dart file with its table replaced (its header and class stay)."""
    num = lambda v: repr(int(v) if v == int(v) else v)
    rows = []
    for ch, g in glyphs.items():
        key = {"'": r"\'", "\\": r"\\", "$": r"\$"}.get(ch, ch if ord(ch) < 0x300 or ord(ch) > 0x36f else f"\\u{ord(ch):04x}")
        strokes = ",".join("[" + ",".join(f"{num(x)},{num(y)}" for x, y in s) + "]" for s in g["strokes"])
        rows.append(f"  '{key}': BoardGlyph({num(g['min'])}, {num(g['max'])}, [{strokes}]),\n")
    head = "const Map<String, BoardGlyph> kBoardGlyphs = {\n"
    return old[:old.index(head)] + head + "".join(rows) + "};\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dart", type=Path)
    a = ap.parse_args()
    data = table()
    JSON.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    if a.dart:
        a.dart.write_text(dart(data["glyphs"], a.dart.read_text(encoding="utf-8")), encoding="utf-8")
