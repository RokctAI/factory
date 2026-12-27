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
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lesson_preview"))
import lesson_preview as LP  # noqa: E402
import board_layout as BL  # noqa: E402
import reel_preview as RP  # noqa: E402

ANIM = {
    "duration_seconds": 20.0,
    "primitives": [
        {"primitive": "text", "position": {"x": .15, "y": .06}, "latex": "A Title", "time": 1.0},
        {"primitive": "text", "position": {"x": .05, "y": .4}, "latex": r"\sin 35^\circ = \frac{h}{20}", "time": 3.0},
        {"primitive": "rect", "position": {"x": .5, "y": .42}, "width": .5, "height": .08, "time": 3.4},
        {"primitive": "rect", "position": {"x": .5, "y": 1.5}, "width": 1.0, "height": 1.0, "time": 5.0},
        {"primitive": "line", "from": {"x": .2, "y": 1.5}, "to": {"x": .4, "y": 1.5}, "time": 6.0},
        {"primitive": "text", "position": {"x": .05, "y": 1.3}, "latex": "a very long line of board text that has to wrap onto the next line", "time": 6.2},
    ],
    "camera": [{"time": 5.0, "target": {"x": .5, "y": 1.5}}],
}


def test_latex_plain():
    assert LP.latex_plain(r"\sin 35^\circ = \frac{h}{20}") == "sin 35° = h/20"
    assert LP.latex_plain(r"h = 11{,}47 \text{ m}") == "h = 11,47 m"
    assert LP.latex_plain(r"\sqrt{0{,}64 + 25}") == "√(0,64 + 25)"
    assert LP.latex_plain("x² − 5x ← mark") == "x⌃2⌟ - 5x ← mark"


def test_maths_keeps_its_meaning_on_one_line():
    """The stack is gone on a one-line board, so brackets must say the same; no Tex command is left as a word."""
    for tex, plain in json.loads((Path(__file__).parent / "fixtures" / "board_plain.json").read_text("utf-8")):
        assert LP.latex_plain(tex) == plain, tex
        assert all(ch in BL.GLYPHS or ch in " \u2003\u00a0°⌃⌄⌟" for ch in plain), tex


def test_a_power_is_raised_and_the_title_is_typed():
    lay = BL.Layout()
    strokes, _ = lay.write("x⌃2⌟", 0, 100, 30, BL.CHALK)
    top = lambda s: min(y for _, y in s.pts)
    assert top(strokes[-1]) < top(strokes[0]) - 8
    assert BL.typed("y = ax⌃2⌟ + 3⌃x+1⌟, CO⌄2⌟") == "y = ax² + 3^(x+1), CO₂"


def test_a_wide_gap_never_starts_a_line():
    for line in BL.wrap("4 × 35 = 140 \u2003 6 × 45 = 270", 26, 200):
        assert not line.startswith(BL.GAP)


def test_every_event_starts_on_its_own_time_and_is_capped():
    bd, lay, dur = LP.build(ANIM)
    starts = {p["time"] for p in ANIM["primitives"]}
    for group in bd.items:
        t0 = min(s.start for s in group)
        assert any(abs(t0 - t) < 1e-6 for t in starts)
        assert max(s.end for s in group) - t0 <= LP.BL.MAX_ITEM_S + 1e-6


def test_title_is_typed_and_camera_frame_rect_skipped():
    bd, lay, _ = LP.build(ANIM)
    assert lay.title == ("A Title", 1.0)
    starts = sorted(round(min(s.start for s in g), 3) for g in bd.items)
    assert 5.0 not in starts  # the 1x1 camera-frame rect drew nothing
    assert lay.band_at(10.0) == 1 and lay.camera_at(10.0) == lay.band_origin(1)


def test_layout_is_live_adding_later_events_never_moves_earlier_ones():
    full = LP.BL.Layout()
    part = LP.BL.Layout()
    prims = sorted(ANIM["primitives"], key=lambda p: p["time"])
    for p in prims:
        full.add_group([p], p["time"])
    for p in prims[:3]:
        part.add_group([p], p["time"])
    assert [s.pts for g in part.items for s in g] == [s.pts for g in full.items[:len(part.items)] for s in g]


def test_scale_to_audio_is_linear():
    out = LP.scale_to(ANIM, 40.0)
    assert out["duration_seconds"] == 40.0
    assert [p["time"] for p in out["primitives"]] == [round(p["time"] * 2, 2) for p in ANIM["primitives"]]
    assert ANIM["primitives"][0]["time"] == 1.0  # input untouched


def test_reel_build_spreads_lines_over_duration():
    brief = {"format": "voiceover-whiteboard", "hook": "Hi", "duration_seconds": 23,
             "on_screen_text": ["x² − 5x + 6 = 0", "x = 2 or x = 3"]}
    bd, dur = RP.build(brief)
    assert dur == 23 and len(bd.items) == 2
    assert abs(min(s.start for s in bd.items[1]) - (3 + 10)) < 1e-6
    assert max(s.end for g in bd.items for s in g) <= dur


def test_struck_working_turns_red_and_boxed_answer_gets_a_tick():
    anim = {"duration_seconds": 10.0, "primitives": [
        {"primitive": "text", "position": {"x": .15, "y": .06}, "latex": "Title", "time": .5},
        {"primitive": "text", "position": {"x": .05, "y": 1.5}, "latex": "15 x cos 40 = 11,49", "time": 1.0},
        {"primitive": "line", "from": {"x": .02, "y": 1.53}, "to": {"x": .97, "y": 1.47}, "time": 2.0},
        {"primitive": "text", "position": {"x": .05, "y": 1.7}, "latex": "c = 19,58 m", "time": 3.0},
        {"primitive": "rect", "position": {"x": .5, "y": 1.7}, "width": .4, "height": .08, "time": 4.0}]}
    bd, _, _ = LP.build(anim)
    first, strike, answer, box = bd.items
    assert all(s.color == LP.B.RED for s in first + strike)
    assert all(s.color != LP.B.RED for s in answer)
    assert LP.B.GREEN in {s.color for s in box} and LP.B.RED not in {s.color for s in box}


def test_board_never_moves_the_same_way_twice_in_a_row():
    w = LP.BL.WALK
    moves = [(b[0] - a[0], b[1] - a[1]) for a, b in zip(w, w[1:])]
    assert all(m1[0] * m2[0] + m1[1] * m2[1] <= 0 for m1, m2 in zip(moves, moves[1:]))  # always a real turn
    assert len(set(w[:30])) == 30  # never back onto an earlier patch
