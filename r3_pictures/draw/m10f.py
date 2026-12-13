# Grades R-3 maths pictures, batch 10f (2026-12 maths packs).
from sk import *
import re
from content import words
from t05 import town
from t06 import sh, pat
from t07 import sq, socks, sweets_on
from nature import panel, ground, sun, cloud, crescent, stars
from g_shapes import clockface, hands_at

BRICK, MORT = '#D9744A', '#F2E2C8'


def ri(v):
    return round(v, 1)


def foot(x, y, s=1, rot=0, col='#C98B4E'):
    """A small footprint, toes up before rotation."""
    return g(x, y, s, E(0, 6, 9, 14, col, 3), C(-6, -13, 3, col, 2), C(0, -15, 3, col, 2), C(6, -13, 3, col, 2), rot=rot)


def grid_pts(n, x0, y0, w, hh, cols=None):
    cols = cols or max(1, round(math.sqrt(n * w / hh)))
    rows = -(-n // cols)
    cw, rh = w / cols, hh / rows
    out = []
    for i in range(n):
        r_, c_ = divmod(i, cols)
        inrow = min(cols, n - r_ * cols)
        out.append((ri(x0 + w / 2 + (c_ - (inrow - 1) / 2) * cw), ri(y0 + rh * (r_ + .5))))
    return out, min(cw, rh)


def shell_m(x, y, r=10, col='#FFC9DE'):
    return (P(f'M{ri(x - r * .3)} {ri(y + r * .8)}L{ri(x - r)} {ri(y)}A{r} {r} 0 0 1 {ri(x + r)} {y}L{ri(x + r * .3)} {ri(y + r * .8)}Z', col, 2.5)
            + P(f'M{x} {ri(y + r * .7)}L{ri(x - r * .5)} {ri(y - r * .6)}M{x} {ri(y + r * .7)}V{ri(y - r * .9)}M{x} {ri(y + r * .7)}L{ri(x + r * .5)} {ri(y - r * .6)}', None, 2))


def group_boxes(counts, item, cols=None, hl=None, rmax=10):
    """Side-by-side groups in trays; item(x, y, r) draws one thing."""
    n = len(counts)
    w = 184 / n
    o = S(100, 182, 92)
    for i, k in enumerate(counts):
        x0 = 8 + i * w
        o += R(ri(x0 + 3), 26, ri(w - 6), 148, '#FFE08A' if hl == i else WHITE, rx=12, sw=4)
        pts, cell = grid_pts(k, x0 + 6, 32, w - 12, 136, cols)
        r = min(rmax, cell * .38)
        o += ''.join(item(x, y, r) for x, y in pts)
    return o


def items_in(n, item, box=(14, 24, 172, 152), cols=None, rmax=14):
    pts, cell = grid_pts(n, *box, cols=cols)
    r = min(rmax, cell * .36)
    return ''.join(item(x, y, r) for x, y in pts)


def pv(heads, digits, hl=None, ring=False):
    """A place value chart: header letters over digit cells."""
    n = len(heads)
    w = min(60, 172 / n)
    x0 = 100 - w * n / 2
    o = S(100, 166, 84)
    for i, (hd, d) in enumerate(zip(heads, digits)):
        x = ri(x0 + i * w)
        o += R(x, 40, ri(w), 36, B, sw=4) + R(x, 76, ri(w), 76, '#FFE08A' if i == hl else WHITE, sw=4)
        o += boxed([hd], x, 40, w, 36, 22) + boxed([d], x, 76, w, 76, 44)
        if ring and i == hl:
            o += C(ri(x + w / 2), 114, 30, None, 5, f'stroke="{RED}"')
    return o


def pizza_cut(n):
    o = S(100, 176, 70) + body('pizza')
    return o + P(''.join(f'M100 100 L{ri(100 + 70 * math.cos(math.radians(-90 + 360 * i / n)))} {ri(100 + 70 * math.sin(math.radians(-90 + 360 * i / n)))}' for i in range(n)), None, 6)


def minibus(x, y, s=1, num=None, col=WHITE):
    """A minibus taxi seen from the side, centred on (x, y)."""
    o = P('M-82 30 L-82 -24 Q-80 -40 -62 -42 L56 -42 Q74 -40 84 -10 L86 30 Z', col)
    o += R(-74, -34, 30, 22, B, rx=4, sw=4) + R(-38, -34, 30, 22, B, rx=4, sw=4) + R(-2, -34, 30, 22, B, rx=4, sw=4) + P('M36 -34 L58 -34 Q68 -30 74 -12 L36 -12 Z', B, 4)
    o += P('M-80 4 H84', None, 7, f'stroke="{GOLD}"')
    o += C(-50, 32, 14, INK) + C(-50, 32, 5, GREY, 0) + C(54, 32, 14, INK) + C(54, 32, 5, GREY, 0)
    if num:
        o += R(-36, -6, 60, 30, WHITE, rx=6, sw=4) + boxed([num], -36, -6, 60, 30, 24)
    return g(x, y, s, o)


def police_car(x, y, s=1):
    o = P('M-60 20 L-60 0 Q-60 -8 -50 -10 L-34 -12 L-22 -32 Q-18 -38 -10 -38 L20 -38 Q28 -38 32 -30 L42 -12 Q60 -8 60 4 L60 20 Z', WHITE)
    o += R(-12, -50, 24, 10, BLUE, rx=3, sw=4) + P('M-58 4 H58', None, 7, f'stroke="{BLUE}"')
    o += P('M-18 -14 L-10 -30 L0 -30 L0 -14 Z M6 -14 L6 -30 L18 -30 L28 -14 Z', B, 4)
    o += C(-34, 22, 11, INK) + C(34, 22, 11, INK)
    return g(x, y, s, o)


def spaza(windows=2):
    """A small corner shop with a painted wall and barred windows."""
    o = S(100, 184, 92) + R(16, 60, 168, 120, '#FFD2B0') + P('M8 64 L100 30 L192 64 Z', GREEN)
    o += R(36, 68, 128, 22, RED, rx=4, sw=4) + P('M50 79 H150', None, 4, f'stroke="{WHITE}" stroke-dasharray="10 8"')
    xs = {1: [48], 2: [48, 152], 4: [32, 68, 132, 168]}[windows]
    for x in xs:
        o += R(x - 14, 104, 28, 30, B, rx=3, sw=4) + P(f'M{x - 5} 104 V134 M{x + 5} 104 V134', None, 3)
    return o + R(86, 116, 28, 64, BROWN, sw=4) + dot(108, 150, 3)


def portrait(name, **kw):
    """A framed picture of a person with a name plate (the name comes from the slug)."""
    o = R(32, 10, 136, 140, '#FFF3DE', rx=10) + R(42, 20, 116, 120, B, rx=6, sw=4)
    o += g(100, 196, .86, person(**kw))
    o += P('M32 10h136v140h-136Z M42 20v120h116v-120Z', '#FFF3DE', 0, 'fill-rule="evenodd"') + R(32, 10, 136, 140, None, rx=10) + R(42, 20, 116, 120, None, rx=6, sw=4)
    o += card([name], 26, 152, 148, 38, col=WHITE, size=22)
    return S(100, 190, 80) + o


def share(plates, per, left):
    """Plates of sweets shared out, with any left over on top."""
    o = S(100, 186, 92)
    cols = min(plates, 3)
    rows = -(-plates // cols)
    for p in range(plates):
        r_, c_ = divmod(p, cols)
        inrow = min(cols, plates - r_ * cols)
        x = ri(100 + (c_ - (inrow - 1) / 2) * 62)
        y = ri(186 - (rows - r_) * 46 + 20)
        k = 1.4 if plates <= 2 else 1
        if plates <= 2:
            x, y = ri(100 + (p - (plates - 1) / 2) * 92), 140
        o += E(x, y, ri(28 * k), ri(11 * k), WHITE, 3)
        o += ''.join(mini('sweet', ri(x + (-12 + (j % 2) * 24 if per > 2 else -10 + j * 20) * k), ri(y - (6 + (j // 2) * 12 if per > 2 else 6) * k), ri(6 * k), [ROSE, BLUE, GOLD, GREEN][j % 4]) for j in range(per))
    return o + ''.join(mini('sweet', ri(100 - (left - 1) * 22 + 44 * j), 40, 12, PURPLE) for j in range(left))


def egg_tray(n):
    rows = 2 if n <= 10 else 4
    w, hh = 172, rows * 34 + 12
    y0 = 100 - hh / 2
    o = S(100, y0 + hh + 14, 92) + R(14, ri(y0), w, ri(hh), '#D8C3A5', rx=10)
    for i in range(rows * 5):
        r_, c_ = divmod(i, 5)
        cx, cy = ri(14 + w / 5 * (c_ + .5)), ri(y0 + 6 + 34 * (r_ + .5))
        o += C(cx, cy, 14, '#C8AE88', 3)
        if i < n:
            o += E(cx, ri(cy - 3), 10, 13, CREAM, 3)
    return o


def peg_m(x, y, col, big=True):
    r = 16 if big else 9
    return C(x, ri(y - r * .6), r, col, 4) + R(x - 4, ri(y + r * .3), 8, 10, col, rx=2, sw=3)


def pegboard(items, col=TAN):
    """A row of pegs on a board; items are (colour, big) or None for an empty hole."""
    n = len(items)
    o = S(100, 152, 90) + R(10, 64, 180, 76, col, rx=10)
    step = 172 / n
    for i, it in enumerate(items):
        x = ri(14 + step * (i + .5))
        o += C(x, 118, 4, INK, 0)
        if it:
            o += peg_m(x, 102, it[0], it[1] if len(it) > 1 else True)
    return o


def marble_m(x, y, r):
    return C(x, y, r, BLUE, 2.5)


def star_m(x, y, r):
    return mini('star', x, y, r, GOLD)


def leaf_m(x, y, r):
    return mini('leaf', x, y, r, GREEN)


def stone_m(x, y, r, col='#A7ADB8'):
    return P(f'M{ri(x - r)} {ri(y + r * .5)}Q{ri(x - r)} {ri(y - r * .7)} {ri(x)} {ri(y - r * .7)}Q{ri(x + r * 1.1)} {ri(y - r * .6)} {ri(x + r)} {ri(y + r * .5)}Z', col, 3)


def drop(x, y, r=8, col=BLUE):
    return P(f'M{ri(x)} {ri(y - r * 1.5)}Q{ri(x + r)} {ri(y)} {ri(x + r)} {ri(y + r * .3)}A{r} {r} 0 0 1 {ri(x - r)} {ri(y + r * .3)}Q{ri(x - r)} {ri(y)} {ri(x)} {ri(y - r * 1.5)}Z', col, 3)


def rain_cloud(nd):
    o = S(100, 184, 70) + thing('cloud', 100, 62, .62)
    pts, _ = grid_pts(nd, 30, 106, 140, 72, cols=min(nd, 4))
    return o + ''.join(drop(x, y, 9) for x, y in pts)


def sticker_sheet(n):
    o = S(100, 184, 80) + R(30, 16, 140, 164, WHITE, rx=10)
    pts, cell = grid_pts(n, 36, 24, 128, 148, cols=2)
    cols = [GOLD, ROSE, B, G, PU, OR]
    for i, (x, y) in enumerate(pts):
        o += C(x, y, 20, cols[i % 6], 4) + mini('star', x, y, 11, WHITE if i % 2 else RED)
    return o


def straw(x, y1, y2, col):
    return P(f'M{x} {y1} V{y2}', None, 14) + P(f'M{x} {y1} V{y2}', None, 7, f'stroke="{col}"')


def straws(a, b):
    o = S(100, 176, 90) + ''.join(straw(26 + i * 20, 50, 150, RED) for i in range(a))
    x = 26 + a * 20 + 6
    o += text('+', x + 8, 114, 40)
    return o + ''.join(straw(x + 36 + i * 20, 50, 150, BLUE) for i in range(b))


def tower(n, col=BLUE, x=100, by=176):
    s = min(26, 150 / n)
    o = S(x, by + 4, 40)
    for i in range(n):
        o += R(ri(x - s / 2), ri(by - (i + 1) * s), ri(s), ri(s), [col, Y][i % 2], rx=2, sw=4)
    return o


def lunchbox(*inside, col=BLUE):
    return (S(100, 178, 84) + P('M30 70 L170 70 L160 40 L40 40 Z', col) + R(20, 76, 160, 92, col, rx=12)
            + R(32, 86, 136, 72, '#EAF6FF', rx=8, sw=4) + ''.join(inside))


def sandwich_m(x, y, s=1, col='#F6D7A7'):
    return g(x, y, s, R(-34, -34, 68, 68, col, rx=8), R(-26, -26, 52, 52, CREAM, rx=4, sw=0), P('M-28 4 Q-14 -6 0 4 Q14 14 28 4', None, 4, f'stroke="{GREEN}"'))


def tile_icon(slug, col, s=.62):
    return S(100, 182, 70) + R(26, 26, 148, 148, col, rx=24) + thing(slug, 100, 100, s)


def bar_card(items):
    return S(100, 150, 84) + tile_row(items, y=72, hgt=60, cols=[WHITE] * len(items))


def wheelbarrow(*load):
    o = S(100, 182, 84) + P('M150 120 L186 160', None, 8) + P('M46 146 L36 176 M80 146 L88 176', None, 7) + ''.join(load)
    return o + P('M16 86 L164 86 L142 146 L48 146 Z', '#5FA35F') + C(150, 160, 18, INK) + C(150, 160, 7, GREY, 0) + P('M164 86 L186 70', None, 8)


def brick_m(x, y, w=34, hh=16):
    return R(ri(x - w / 2), ri(y - hh / 2), w, hh, BRICK, rx=2, sw=4)


def wall_rows(x0, y0, w, rows, bh=8, bw=16):
    o = R(x0, y0, w, rows * bh, MORT, sw=4)
    for r_ in range(rows):
        yy = y0 + bh * (r_ + .5)
        o += P(f'M{x0 + 3} {ri(yy)} H{x0 + w - 3}', None, bh - 2, f'stroke="{BRICK}" stroke-linecap="butt" stroke-dasharray="{bw - 2} 2" stroke-dashoffset="{(bw / 2) * (r_ % 2):g}"')
    return o + R(x0, y0, w, rows * bh, None, sw=4)


def crowd_rows(x0, y0, w, rows, gap=9):
    o = ''
    skins = [SKIN1, SKIN2, SKIN3, SKIN2]
    shirts = [RED, BLUE, GOLD, GREEN, PURPLE, ORANGE]
    for r_ in range(rows):
        yy = ri(y0 + r_ * 13)
        off = (r_ % 2) * gap / 2
        o += P(f'M{x0 + off:g} {ri(yy + 6)} H{x0 + w}', None, 8, f'stroke="{shirts[r_ % 6]}" stroke-dasharray="0 {gap}"')
        o += P(f'M{x0 + off:g} {yy} H{x0 + w}', None, 6, f'stroke="{skins[r_ % 4]}" stroke-dasharray="0 {gap}"')
    return o


def half_orange(x, y, r):
    return (P(f'M{x - r} {y} A{r} {r} 0 0 0 {x + r} {y} Z', ORANGE) + P(f'M{x - r + 7} {y + 1} A{r - 7} {r - 7} 0 0 0 {x + r - 7} {y + 1} Z', '#FFD25A', 0)
            + P(f'M{x} {y + 2} V{y + r - 12} M{x} {y + 2} L{x - r + 16} {y + r * .5:g} M{x} {y + 2} L{x + r - 16} {y + r * .5:g}', None, 3, f'stroke="{WHITE}"') + P(f'M{x - r} {y} H{x + r}', None, 6))


def claw_foot(x, y):
    o = ''.join(P(f'M{x} {y} L{x + dx} {y + dy}', None, 11, f'stroke="{GOLD}"') for dx, dy in ((-24, -24), (-8, -34), (8, -34), (24, -24)))
    return P(''.join(f'M{x} {y} L{x + dx} {y + dy}' for dx, dy in ((-24, -24), (-8, -34), (8, -34), (24, -24))), None, 19) + o + C(x, y, 12, GOLD, 0) + P(
        ''.join(f'M{x + dx} {y + dy} l{ex} {ey}' for dx, dy, ex, ey in ((-24, -24, -3, -9), (-8, -34, -1, -9), (8, -34, 1, -9), (24, -24, 3, -9))), None, 5)


def owl_wings(x, y, s):
    return g(x - 100 * s, y - 100 * s, s, P('M60 110 Q-4 60 0 130 Q30 116 60 150 Z', '#7A5230'), P('M140 110 Q204 60 200 130 Q170 116 140 150 Z', '#7A5230'), body('owl'))


def bug_m(x, y, r):
    return E(x, y, r, ri(r * 1.2), RED, 3) + C(x, ri(y - r * 1.2), ri(r * .55), INK, 0) + P(f'M{x} {ri(y - r * .8)}V{ri(y + r * 1.1)}', None, 2) + dot(ri(x - r * .45), y, ri(r * .2)) + dot(ri(x + r * .45), ri(y + r * .3), ri(r * .2))


def page(n_bugs, num):
    o = S(100, 186, 76) + R(26, 12, 148, 172, WHITE, rx=8)
    pts, _ = grid_pts(n_bugs, 36, 22, 128, 96, cols=3)
    o += ''.join(bug_m(x, y, 12) for x, y in pts)
    return o + R(66, 124, 68, 52, '#FFE08A', rx=8) + boxed([num], 66, 124, 68, 52, 40)


def ndebele_panel(x0, y0, w, hh, tris=6):
    o = R(x0, y0, w, hh, WHITE, sw=5)
    tw = w / tris
    cols = [RED, BLUE, GOLD, GREEN, PURPLE, RED]
    return o + ''.join(P(f'M{ri(x0 + i * tw + 4)} {ri(y0 + hh - 6)} L{ri(x0 + (i + .5) * tw)} {ri(y0 + 8)} L{ri(x0 + (i + 1) * tw - 4)} {ri(y0 + hh - 6)} Z', cols[i % 6], 4) for i in range(tris))


def lion_face(x, y, r):
    return C(x, y, r, ORANGE, 3) + C(x, ri(y + r * .1), ri(r * .66), GOLD, 3) + dot(ri(x - r * .25), ri(y - r * .05), 2) + dot(ri(x + r * .25), ri(y - r * .05), 2) + dot(x, ri(y + r * .3), 2.5)


def zebra_face(x, y, r):
    return (P(f'M{ri(x - r * .5)} {ri(y - r * .8)}l-4 -8l9 4M{ri(x + r * .5)} {ri(y - r * .8)}l4 -8l-9 4', WHITE, 3) + E(x, y, ri(r * .7), r, WHITE, 3)
            + P(f'M{ri(x - r * .7)} {ri(y - r * .4)}h{ri(r * .5)}M{ri(x + r * .7)} {ri(y - r * .4)}h-{ri(r * .5)}M{ri(x - r * .7)} {y}h{ri(r * .4)}M{ri(x + r * .7)} {y}h-{ri(r * .4)}', None, 3)
            + E(x, ri(y + r * .6), ri(r * .55), ri(r * .4), GREY, 3) + dot(ri(x - r * .3), ri(y - r * .2), 2) + dot(ri(x + r * .3), ri(y - r * .2), 2))


def owl_m(x, y, r):
    return (E(x, y, r, ri(r * 1.2), '#8A5A33', 3) + C(ri(x - r * .4), ri(y - r * .3), ri(r * .38), WHITE, 2) + C(ri(x + r * .4), ri(y - r * .3), ri(r * .38), WHITE, 2)
            + dot(ri(x - r * .4), ri(y - r * .3), 2) + dot(ri(x + r * .4), ri(y - r * .3), 2) + P(f'M{ri(x - r * .22)} {ri(y + r * .05)}h{ri(r * .44)}l-{ri(r * .22)} {ri(r * .4)}Z', GOLD, 2))


def street_map():
    o = R(10, 10, 180, 180, G, rx=14) + P('M10 70 H190 M10 130 H190 M70 10 V190 M130 10 V190', None, 16, 'stroke="#BFBFBF"')
    return o + thing('house', 100, 162, .26) + thing('shop', 40, 40, .26) + thing('school', 160, 40, .26) + thing('tree', 160, 100, .26)


# ---- l - m ---------------------------------------------------------------
art('lines', S(100, 182, 84), R(16, 24, 168, 152, WHITE, rx=12),
    P('M30 52 L50 36 L70 52 L90 36 L110 52 L130 36 L150 52 L170 36', None, 6, f'stroke="{RED}"'),
    P('M30 82 H170 M30 100 H170', None, 6, f'stroke="{BLUE}"'),
    P('M30 132 Q47 114 65 132 Q82 150 100 132 Q117 114 135 132 Q152 150 170 132', None, 6, f'stroke="{DGREEN}"'),
    P('M30 160 H170', None, 6, f'stroke="{PURPLE}" stroke-dasharray="14 10"'))
art('lions_zebras_six', S(100, 184, 92), *[lion_face(ri(17 + i * 33.2), 58, 15) for i in range(6)], *[zebra_face(ri(17 + i * 33.2), 140, 15) for i in range(6)])
art('lunchbox_fruit_1', lunchbox(apple(62, 122, 20), thing('banana', 136, 122, .3)))
art('lunchbox_fruit_2', lunchbox(thing('orange', 70, 122, .3), thing('grapes', 132, 120, .3), col=ROSE))
art('lunchbox_sandwich_1', lunchbox(sandwich_m(100, 122, .9), col=GREEN))
art('lunchbox_sandwich_2', lunchbox(sandwich_m(68, 122, .7), sandwich_m(132, 122, .7), col=PURPLE))
art('lunchbox_sandwich_3', lunchbox(sandwich_m(100, 122, .9, '#E3A75F'), col=ORANGE))
art('made_by_people', S(100, 184, 90), R(14, 24, 172, 74, WHITE, rx=8),
    *[P(f'M{20 + i * 28} 90 L{34 + i * 28} 34 L{48 + i * 28} 90 Z', [RED, BLUE, GOLD, GREEN, PURPLE, RED][i], 4) for i in range(6)],
    P('M26 118 Q100 196 174 118', None, 4), *[C(ri(100 + 70 * math.cos(math.radians(164 - i * 14.8))), ri(128 + 36 * math.sin(math.radians(164 - i * 14.8))), 7, [RED, WHITE, BLUE, GOLD][i % 4], 3) for i in range(11)])
art('map_door_to_mat_four_steps', S(100, 184, 90), R(14, 20, 172, 156, '#F4E7CF', rx=8), R(14, 74, 14, 52, BROWN, sw=4),
    R(150, 64, 26, 72, ORANGE, rx=4), P('M150 78 H176 M150 122 H176', None, 3),
    *[foot(52 + i * 26, 100 + (-12 if i % 2 else 12), 1, 90) for i in range(4)])
art('map_forward_2_left_to_shop', S(100, 190, 80), street_map(), mini('star', 100, 140, 10, RED))
for _p, _s in (('park', 'park'), ('school', 'school'), ('shop', 'shop')):
    art('map_place_' + _p, S(100, 186, 70), R(20, 20, 160, 160, G, rx=20), thing(_s, 96, 104, .6) if _s != 'park' else thing('tree', 70, 100, .46) + thing('bench', 132, 130, .34),
        P('M152 24 Q172 24 172 44 Q172 60 152 78 Q132 60 132 44 Q132 24 152 24 Z', RED), C(152, 44, 7, WHITE, 3))
art('map_school_route', S(100, 190, 80), R(10, 10, 180, 180, G, rx=14), P('M10 150 H190 M60 10 V190 M140 10 V190', None, 16, 'stroke="#BFBFBF"'),
    thing('house', 28, 172, .18), thing('school', 100, 50, .3), P('M40 150 H60 V96 H140 V60', None, 5, f'stroke="{RED}" stroke-dasharray="10 7"'), arrow(140, 72, 140, 54, RED, 5))
art('map_sipho_4_blocks', S(100, 186, 92), R(6, 120, 188, 22, '#BFBFBF', sw=0), *[R(ri(36 + i * 31), 82, 26, 32, [Y, PK, B, OR][i], rx=3, sw=4) for i in range(4)],
    peg('sipho', 18, 150, 60), thing('tree', 176, 100, .26), arrow(36, 131, 160, 131, RED, 5))
art('marble_groups_eleven_fourteen_eighteen', group_boxes([11, 14, 18], marble_m, cols=3))
art('mat_eight_foot_paces', S(100, 170, 92), R(10, 70, 180, 64, ORANGE, rx=6), P('M10 82 H190 M10 122 H190', None, 3, f'stroke="{RED}"'),
    *[foot(ri(21 + i * 22.2), 94 + 16 * (i % 2), .7, 90) for i in range(8)])
art('mat_seven_paces', S(100, 170, 92), R(10, 70, 180, 64, SKY, rx=6), P('M10 82 H190 M10 122 H190', None, 3, f'stroke="{WHITE}"'),
    *[foot(ri(23 + i * 25.5), 94 + 16 * (i % 2), .76, 90) for i in range(7)])
art('maths_words_helpers', S(100, 186, 90), who_('teacher', 44, 186, .82, arms='point'),
    *[R(96 + (i % 2) * 48, 30 + (i // 2) * 52, 42, 42, TILES[i], rx=8) + boxed([t], 96 + (i % 2) * 48, 30 + (i // 2) * 52, 42, 42, 30) for i, t in enumerate('+-><')])
art('measuring_jug', S(100, 180, 70), jug(.6, 96, 176, 140, 96, marks=5))
art('milk_bottle_1_litre', S(100, 184, 60), thing('milk_bottle', 88, 100, .9), R(130, 20, 58, 38, Y, rx=8), boxed(['1 L'], 130, 20, 58, 38, 20))
art('milk_chart_five_families', R(6, 6, 188, 188, WHITE, rx=10),
    *[boxed([nm], 10, 10 + i * 36, 80, 36, 14) + ''.join(
        R(98 + j * 13, 17 + i * 36, 10, 22, WHITE, rx=2, sw=3) for j in range(v))
      for i, (nm, v) in enumerate((('Dube', 4), ('Naidoo', 6), ('Botha', 3), ('Khumalo', 5), ('Mokoena', 7)))], P('M92 10 V190', None, 3))
_mj = words('m10f:milk_litre_juice_box', 2)
art('milk_litre_juice_box', S(100, 184, 90), thing('milk_bottle', 56, 92, .66), thing('juice_box', 150, 120, .38),
    R(20, 158, 72, 30, Y, rx=6), boxed([_mj[0]], 20, 158, 72, 30, 18), R(110, 158, 80, 30, Y, rx=6), boxed([_mj[1]], 110, 158, 80, 30, 16))
art('minibus_taxi', S(100, 156, 90), minibus(100, 106, 1))
for _m in ('august', 'july', 'september'):
    art('month_' + _m, S(100, 170, 80), card([_m.capitalize()], 14, 46, 172, 112, col='#EAF6FF', size=fit(_m.capitalize(), 150, 40)))
alias('month_february', 'card_february')
alias('month_october', 'card_october')
art('mug_behind_kettle', S(100, 180, 80), thing('mug', 110, 74, .42), thing('kettle', 92, 118, .66))
art('mug_in_front_of_kettle', S(100, 180, 80), thing('kettle', 92, 96, .66), thing('mug', 128, 150, .34))
art('mug_on_kettle', S(100, 184, 66), thing('kettle', 100, 126, .64), thing('mug', 100, 48, .3))
art('naidoo', S(100, 186, 92), thing('family', 74, 104, .72), thing('milk_bottle', 160, 122, .4), R(136, 20, 54, 34, Y, rx=8), boxed(['6 L'], 136, 20, 54, 34, 18))
art('naledi_balloons_6', S(100, 186, 70), who_('zola', 70, 186, .8, arms='give'),
    *[P(f'M118 108 L{ri(88 + 18 * i)} {ri(62 - (i % 2) * 22)}', None, 2) for i in range(6)],
    *[E(ri(88 + 18 * i), ri(48 - (i % 2) * 22), 12, 15, [RED, BLUE, GOLD, GREEN, ROSE, PURPLE][i], 4) for i in range(6)])
art('nature', S(100, 184, 92), thing('leaf', 50, 58, .34), thing('shell', 150, 58, .34), thing('flower', 50, 140, .34), thing('zebra', 150, 140, .34))
art('ndebele_pattern_six_triangles', S(100, 160, 92), R(8, 56, 184, 92, INK, rx=4), ndebele_panel(14, 62, 172, 80, 6))
art('ndebele_wall', S(100, 186, 92), R(16, 60, 168, 120, WHITE), P('M8 64 L100 22 L192 64 Z', '#C9A060'),
    ndebele_panel(24, 72, 152, 40, 6), R(86, 124, 28, 56, BROWN, sw=4), R(30, 124, 40, 46, GOLD, sw=4), R(130, 124, 40, 46, BLUE, sw=4),
    P('M30 147 H70 M50 124 V170 M130 147 H170 M150 124 V170', None, 4))
art('ndebele_wall_pattern', S(100, 170, 92), R(8, 50, 184, 100, WHITE, rx=4), P('M8 64 H192 M8 136 H192', None, 5),
    *[P(f'M{14 + i * 44} 126 L{26 + i * 44} 76 L{38 + i * 44} 126 Z', [RED, GOLD][i % 2], 4) + R(41 + i * 44, 86, 14, 32, [BLUE, GREEN][i % 2], sw=4) for i in range(4)])
alias('next_to', 'ball_next_to_box')
art('nine, ninety, nine hundred', bar_card(['9', '90', '900']))
art('nine_in_ones', pv('TO', '49', 1))
art('nine_in_tens', pv('TO', '94', 0))
art('nine_symbol_and_word', S(100, 172, 84), R(10, 46, 70, 110, '#FFE08A', rx=12), boxed(['9'], 10, 46, 70, 110, 80), text('=', 100, 112, 30),
    card(['nine'], 120, 66, 72, 70, col='#EAF6FF', size=30))
art('ninety-four, eighty-two, seventy', bar_card(['94', '82', '70']))
art('no tens', pv('HTO', '703', 1, True))
art('no_corners', S(100, 172, 84), C(60, 100, 40, B), E(146, 100, 36, 54, PK))
art('no_pattern', S(100, 150, 90), sh('c', 22, 104, 14, RED), sh('t', 56, 96, 16, GOLD), sh('s', 92, 108, 12, BLUE), sh('c', 124, 92, 10, GREEN),
    sh('t', 152, 108, 12, PURPLE), sh('s', 180, 96, 14, ORANGE))
art('not food', S(100, 184, 92), thing('ball', 50, 60, .34), thing('car', 148, 60, .4), thing('book', 52, 142, .36), thing('teddy', 148, 142, .34))
art('not thirds', S(100, 172, 80), R(24, 50, 152, 100, '#F6D7A7', rx=10), R(32, 58, 136, 84, CREAM, rx=6, sw=0), P('M96 50 V150 M136 50 V150', None, 6))
art('not two', S(100, 160, 80), *[apple(50 + i * 50, 110, 22) for i in range(3)])
art('on top of', S(100, 184, 80), thing('table', 100, 120, .8), thing('book', 100, 62, .36))
art('one fifth', S(100, 176, 70), frac_circle(5, 1, 100, 100, 70, ROSE, CREAM))
art('one left over', share(2, 4, 1))
art('one quarter', sq(4, 1))
art('one third', S(100, 166, 80), frac_rect(3, 1, 24, 60, 152, 84, PURPLE, WHITE))
art('one whole', S(100, 166, 80), frac_rect(3, 3, 24, 60, 152, 84, PURPLE, WHITE))
art('one, three', bar_card(['1', '3']))
art('one, two, three', bar_card(['1', '2', '3']))
art('one_half', S(100, 176, 70), frac_circle(2, 1, 100, 100, 70, BLUE, WHITE))
art('one_whole', S(100, 176, 70), C(100, 100, 70, BLUE))
art('opposites_big_small', S(100, 180, 90), thing('teddy', 70, 100, .8), thing('teddy', 160, 150, .3))
art('orange_big', S(100, 182, 70), body('orange'))
art('orange_small', S(100, 150, 34), thing('orange', 100, 120, .38))
art('orange_halves_equal', S(100, 150, 90), half_orange(52, 92, 40), half_orange(148, 92, 40))
art('orange_halves_unequal', S(100, 150, 90), half_orange(60, 88, 50), half_orange(158, 100, 26))
art('oval_red', S(100, 176, 60), E(100, 100, 50, 70, RED))
art('owl_feet_claws_eight', S(100, 180, 80), E(100, 70, 70, 62, '#8A5A33'), E(100, 84, 44, 40, '#E8D2B0', 0), R(10, 128, 180, 20, BROWN, rx=8), claw_foot(64, 136), claw_foot(136, 136))
art('owl_night', panel(NIGHT), crescent(150, 50, 22), stars([(40, 40), (106, 30)], 6), P('M10 156 L190 136', None, 10, f'stroke="{BROWN}"'), thing('owl', 92, 100, .5))
art('owls_five_beaks', S(100, 168, 92), P('M8 140 H192', None, 10, f'stroke="{BROWN}"'), *[owl_m(24 + i * 38, 108, 16) for i in range(5)])
art('owls_tree_ten', S(100, 186, 80), P('M90 186 L94 120 L106 120 L110 186 Z', BROWN), E(100, 92, 92, 72, GREEN),
    *[owl_m(x, y, 12) for x, y in ((40, 70), (70, 50), (100, 40), (130, 50), (160, 70), (36, 110), (70, 96), (100, 84), (130, 96), (164, 110))])
art('owls_two_wings', S(100, 168, 92), owl_wings(52, 100, .42), owl_wings(148, 100, .42))
art('page_bugs_six_right', page(6, '6'))
art('page_bugs_six_wrong', page(5, '6'))
art('paintbrush', S(100, 176, 60), P('M60 170 L128 62', None, 20), P('M60 170 L128 62', None, 10, f'stroke="{BROWN}"'), P('M120 74 L144 36 L156 30 L154 44 L132 80 Z', GREY),
    P('M144 36 L168 12 L176 18 Q170 38 156 44 Z', BLUE))
art('pairs_eyes_ears_hands', S(100, 186, 70), who_('sipho', 100, 186, 1, arms='up'))
art('pants', S(100, 182, 56), P('M54 30 L146 30 L158 176 L114 176 L100 80 L86 176 L42 176 Z', NIGHT), P('M54 46 H146 M100 46 V70', None, 5))
art('patterns_around_us', S(100, 186, 92), g(4, 4, .46, R(16, 60, 168, 120, WHITE), P('M8 64 L100 22 L192 64 Z', '#C9A060'), ndebele_panel(24, 72, 152, 60, 5)),
    g(104, 4, .46, R(10, 40, 180, 120, WHITE, rx=10), *[C(30 + i * 20, 100, 9, [RED, WHITE, BLUE, GOLD, GREEN][i % 5], 4) for i in range(8)]),
    thing('zebra', 52, 148, .44),
    g(104, 100, .46, *[P(f'M{x - 20} {y} l10 -17 h20 l10 17 l-10 17 h-20 Z', GOLD, 5) for x, y in ((70, 66), (130, 66), (40, 100), (100, 100), (160, 100), (70, 134), (130, 134))]))
art('peg_green', S(100, 170, 40), C(100, 96, 36, GREEN), R(88, 130, 24, 30, GREEN, rx=6))
art('pegboard_red_blue', pegboard([(RED,), (BLUE,), (RED,), (BLUE,)]))
art('pegs_big_big_wrong', pegboard([(GOLD, True)] * 4, col=WHITE))
art('pegs_big_small', pegboard([(GOLD, True), (GOLD, False)] * 2))
art('pegs_big_small_same', pegboard([(GOLD, True), (GOLD, False)] * 2, col=WHITE))
art('pegs_blue_yellow', pegboard([(BLUE,), (GOLD,), (BLUE,), (GOLD,), None]))
art('pegs_red_blue_same', pegboard([(RED,), (BLUE,)] * 2, col=WHITE))
art('pegs_red_red_wrong', pegboard([(RED,), (RED,), (BLUE,), (BLUE,)], col=WHITE))
art('pen_inside_box', S(100, 180, 80), P('M30 96 L170 96 L156 170 L44 170 Z', '#C98E50'), thing('pen', 104, 88, .5), P('M36 118 L164 118 L156 170 L44 170 Z', '#D9A066'))
art('pen_next_to_box', S(100, 180, 90), P('M20 96 L120 96 L110 170 L30 170 Z', '#D9A066'), thing('pen', 156, 116, .5))
art('picture_house_shapes_seven', S(100, 186, 90), R(116, 34, 16, 40, BROWN, sw=4), P('M30 96 L90 40 L150 96 Z', RED), R(40, 96, 100, 82, Y),
    R(52, 108, 26, 26, B, sw=4), R(102, 108, 26, 26, B, sw=4), R(76, 136, 28, 42, BROWN, sw=4), C(168, 40, 18, GOLD))
art('piles_hundreds_tens', S(100, 180, 92),
    *[R(14 + i * 8, 62 - i * 8, 70, 70, Y, sw=4) + P(''.join(f'M{14 + i * 8 + k * 7} {62 - i * 8}v70M{14 + i * 8} {62 - i * 8 + k * 7}h70' for k in range(1, 10)), None, 1.5) for i in range(2)],
    *[R(118 + i * 16, 40, 10, 100, B, sw=3) + P(''.join(f'M{118 + i * 16} {40 + k * 10}h10' for k in range(1, 10)), None, 1.5) for i in range(4)])
art('pineapple', S(100, 184, 50), P('M100 64 L80 14 L96 30 L100 6 L104 30 L120 14 Z', GREEN), E(100, 124, 46, 60, GOLD),
    P('M64 92 L136 156 M58 124 L114 178 M86 70 L142 120 M136 92 L64 156 M142 124 L86 178 M114 70 L58 120', None, 3, 'opacity=".5"'))
art('pizza_eight_slices', pizza_cut(8))
alias('pizza_four_parts', 'pizza_quarters')
art('pizza_six_slices', pizza_cut(6))
art('plain_string', S(100, 150, 90), P('M14 70 Q100 170 186 70', None, 6, f'stroke="{BROWN}"'))


# ---- helpers for p - z -----------------------------------------------------
def dog_m(x, y, s=1, col='#C98B4E'):
    """A sitting dog, feet at (x, y)."""
    return g(x, y, s, P('M18 -30 Q34 -40 30 -56', None, 6), E(0, -26, 24, 26, col), C(-14, -58, 18, col), E(-26, -64, 7, 14, '#8A5A33', 3, ),
             dot(-18, -62, 3), C(-30, -52, 5, INK, 0), P('M-10 -2 V-14 M8 -2 V-14', None, 5))


def cat_m(x, y, s=1, col=GREY):
    return g(x, y, s, P('M18 -10 Q40 -16 34 -44', None, 6), E(0, -22, 20, 22, col), P('M-26 -56 L-24 -76 L-12 -64 M2 -64 L12 -76 L12 -56', col, 4), C(-7, -54, 17, col),
             dot(-13, -56, 2.5), dot(-1, -56, 2.5), P('M-10 -46 l3 2 l3 -2', None, 2.5))


def my_seesaw(left, right, tilt=1):
    """A plank on a pivot; tilt=1 means the left end is down. left/right are drawn above each end."""
    a = 26 * tilt
    o = S(100, 182, 90) + P('M80 176 L100 140 L120 176 Z', RED)
    o += g(46, 140 + a, 1, left) + g(160, 140 - a, 1, right)
    return o + P(f'M18 {140 + a * 1.17:.0f} L182 {140 - a * 1.17:.0f}', None, 12) + P(f'M18 {140 + a * 1.17:.0f} L182 {140 - a * 1.17:.0f}', None, 6, f'stroke="{BROWN}"')


def mini_shoe(x, y, s=1, col=BLUE):
    return g(x, y, s, P('M-16 4 L-16 -10 Q-12 -12 -6 -8 L4 -8 Q16 -6 18 4 Z', col, 3), P('M-16 4 H18', None, 4))


def sun_m(x, y, r):
    return P(''.join(f'M{ri(x + r * 1.25 * math.cos(i * .785))} {ri(y + r * 1.25 * math.sin(i * .785))}L{ri(x + r * 1.6 * math.cos(i * .785))} {ri(y + r * 1.6 * math.sin(i * .785))}' for i in range(8)), None, 4, f'stroke="{GOLD}"') + C(x, y, r, GOLD, 3)


def unit_row(items):
    """Pattern pieces inside a dashed box: 's' sun, 'm' moon."""
    n = len(items)
    w = 52 * n + 12
    o = R(ri(100 - w / 2), 64, w, 72, '#FFF8E0', rx=12, sw=4, extra='stroke-dasharray="10 7"')
    for i, k in enumerate(items):
        x = ri(100 - w / 2 + 32 + 52 * i)
        o += sun_m(x, 100, 14) if k == 's' else sh('moon', x, 100, 20, GOLD)
    return S(100, 150, 80) + o


def name_card(name, y=152):
    return card([name], 26, y, 148, 38, col=WHITE, size=22)


def sum_card(lines, y=128, hh=56):
    return card(lines, 14, y, 172, hh, col='#FFF6D8', size=fit(max(lines, key=len), 150, 30))


def tag(lab, x, y, w=52):
    return R(ri(x - w / 2), y - 15, w, 30, Y, rx=6) + boxed([lab], ri(x - w / 2), y - 15, w, 30, 18)


def shirt_m(x, y, s=1, col=SKY, buttons=0):
    o = P('M-30 -50 L-12 -56 Q0 -48 12 -56 L30 -50 L56 -24 L40 -10 L30 -20 L30 54 L-30 54 L-30 -20 L-40 -10 L-56 -24 Z', col)
    o += P('M-12 -56 L0 -40 L12 -56', None, 4)
    if buttons:
        o += ''.join(C(0, ri(-34 + i * 84 / buttons), 4, WHITE, 2.5) for i in range(buttons))
    return g(x, y, s, o)


def scarf_m(x, y, w):
    o = R(ri(x - w / 2), y - 14, w, 28, RED, rx=4)
    o += P(''.join(f'M{ri(x - w / 2 + k)} {y - 14}v28' for k in range(12, w, 22)), None, 7, f'stroke="{WHITE}"')
    o += P(f'M{ri(x - w / 2)} {y - 9}h-8M{ri(x - w / 2)} {y}h-8M{ri(x - w / 2)} {y + 9}h-8M{ri(x + w / 2)} {y - 9}h8M{ri(x + w / 2)} {y}h8M{ri(x + w / 2)} {y + 9}h8', None, 3)
    return o + R(ri(x - w / 2), y - 14, w, 28, None, rx=4)


def toy_car_m(x, y, s=1, col=RED):
    return g(x, y, s, P('M-40 10 L-40 -6 L-26 -8 L-16 -24 L16 -24 L28 -8 L40 -4 L40 10 Z', col), P('M-12 -10 L-8 -20 L0 -20 L0 -10 Z M6 -10 L6 -20 L14 -20 L20 -10 Z', B, 3),
             C(-22, 12, 9, INK), C(24, 12, 9, INK))


def ball_m(x, y, r, col):
    return C(x, y, r, col) + P(f'M{ri(x - r)} {y} Q{x} {ri(y + r * .6)} {ri(x + r)} {y}', None, 3) + C(ri(x - r * .4), ri(y - r * .4), ri(r * .2), WHITE, 0)


def tree_m(x, by, hh, col=GREEN):
    return P(f'M{x - 6} {by} L{x - 4} {ri(by - hh * .4)} L{x + 4} {ri(by - hh * .4)} L{x + 6} {by} Z', BROWN) + E(x, ri(by - hh * .66), ri(hh * .3), ri(hh * .36), col)


def kid(c, x, y, s, **kw):
    return who_(c, x, y, s, **kw)


def sandwich_cut(diag=True, equal=True):
    o = S(100, 174, 86)
    if diag:
        return o + P('M24 62 L130 62 L24 166 Z', '#F6D7A7') + P('M36 72 L106 72 L36 142 Z', CREAM, 0) + P('M176 42 L176 146 L70 146 Z', '#F6D7A7') + P('M164 132 L94 132 L164 62 Z', CREAM, 0)
    a, b = (64, 64) if equal else (96, 36)
    o += R(14, 52, a, 104, '#F6D7A7', rx=6) + R(22, 60, a - 16, 88, CREAM, rx=3, sw=0)
    x2 = 14 + a + 20
    return o + R(x2, 52, b, 104, '#F6D7A7', rx=6) + R(x2 + 8, 60, b - 16, 88, CREAM, rx=3, sw=0)


def plant_tower(n, x, u=10, by=176, col=BLUE):
    top = by - n * u
    o = ''.join(R(x + 14, ri(by - (i + 1) * u), u, u, [col, Y][i % 2], sw=2.5) for i in range(n))
    o += P(f'M{x - 14} {by - 20} V{top + 10}', None, 5, f'stroke="{DGREEN}"')
    o += E(x - 22, ri(top + 30), 9, 5, GREEN, 3) + E(x - 6, ri(top + 50), 9, 5, GREEN, 3) + E(x - 14, top + 8, 6, 10, GREEN, 3)
    return o + P(f'M{x - 28} {by - 22} L{x} {by - 22} L{x - 4} {by} L{x - 24} {by} Z', '#C96A3A', 3)


def tub_m(x, y, s=1, col=BLUE):
    return g(x, y, s, P('M-30 -20 L30 -20 L24 24 L-24 24 Z', col), E(0, -20, 30, 7, WHITE, 3), *[dot(dx, -21, 3, c) for dx, c in ((-14, RED), (-4, GOLD), (8, GREEN), (18, PURPLE))])


def ten_rod(x, y, hh=120, col=B):
    return R(x, y, 12, hh, col, sw=3) + P(''.join(f'M{x} {ri(y + hh * k / 10)}h12' for k in range(1, 10)), None, 1.5)


def stopwatch(x, y, r):
    return R(x - 6, y - r - 14, 12, 10, GREY, rx=2, sw=3) + C(x, y, r, WHITE, 5) + P(f'M{x} {y} V{y - r + 8} M{x} {y} L{x + r * .4:.0f} {y + r * .2:.0f}', None, 4) + dot(x, y, 4)


def bucket_m(x, y, s=1, level=.5):
    o = P('M-40 -40 L40 -40 L30 44 L-30 44 Z', '#EAF6FD')
    if level:
        ly = 44 - 84 * level
        o += P(f'M{-30 - 10 * level:.0f} {ly:.0f} L{30 + 10 * level:.0f} {ly:.0f} L30 44 L-30 44 Z', B, 0)
    return g(x, y, s, o + P('M-40 -40 L40 -40 L30 44 L-30 44 Z', None) + P('M-40 -40 Q0 -86 40 -40', None, 4))


# ---- p - q ---------------------------------------------------------------
art('plants_10_and_14_blocks', S(100, 182, 92), plant_tower(10, 50, 10, 176, BLUE), plant_tower(14, 136, 10, 176, PURPLE))
art('plasters_four_four', group_boxes([4, 4], lambda x, y, r: R(x - 30, y - 10, 60, 20, '#F2C9A0', rx=10, sw=3) + R(x - 10, y - 10, 20, 20, '#E0A878', sw=3), cols=1, rmax=20))
art('plastic_cup', S(100, 178, 60), P('M56 34 L144 34 L130 172 L70 172 Z', '#9BD8F5'), P('M62 70 H138 M66 110 H134 M69 146 H131', None, 3, f'stroke="{WHITE}"'), E(100, 34, 44, 8, WHITE))
art('plastic_spoon', S(100, 178, 60), g(100, 100, 1, E(0, -46, 26, 36, ORANGE), R(-7, -12, 14, 92, ORANGE, rx=7), rot=-30))
art('play_money_4_hundreds_3_tens', R(4, 4, 192, 192, '#F4F7EE', rx=12), *[note(100, 56 + 88 * (i % 2), 36 + 48 * (i // 2), 80) for i in range(4)],
    *[note(10, 38 + 62 * i, 160, 56) for i in range(3)])
art('play_money_4_hundreds_5_tens', R(4, 4, 192, 192, '#F4F7EE', rx=12), *[note(100, 56 + 88 * (i % 2), 30 + 42 * (i // 2), 76) for i in range(4)],
    *[note(10, 38 + 62 * i, 132, 54) for i in range(3)], *[note(10, 69 + 62 * i, 172, 54) for i in range(2)])
art('police_cars_seven', S(100, 184, 92), *[police_car(x, y, .44) for x, y in ((58, 46), (142, 46), (36, 104), (100, 104), (164, 104), (58, 162), (142, 162))])
for _n, _kw in (('anika', dict(skin=SKIN3, shirt=GREEN, hairstyle='long', haircol=GOLD, skirt=True)),
                ('gogo', CH['gogo']), ('lerato', dict(skin=SKIN2, shirt=ROSE, hairstyle='puffs', skirt=True)),
                ('mandla', dict(skin=SKIN2, shirt=BLUE, hairstyle='short')), ('naledi', dict(skin=SKIN1, shirt=PURPLE, hairstyle='bun', skirt=True)),
                ('pieter', dict(skin=SKIN3, shirt=ORANGE, hairstyle='short', haircol=BROWN)), ('sipho', CH['sipho']), ('thabo', CH['jabu']),
                ('zanele', dict(skin=SKIN2, shirt=GOLD, hairstyle='long', skirt=True))):
    art('portrait_' + _n, portrait(_n.capitalize(), **_kw))
art('pumpkin_and_sweet', S(100, 168, 92), thing('pumpkin', 66, 104, .62), thing('sweet', 164, 140, .2))
art('quarters_make_whole', S(100, 166, 92), *[P(f'M{48 + dx} {100 + dy} l{q[0] * .9:g} 0 A36 36 0 0 {q[2]} {48 + dx} {100 + dy + q[1] * .9:g} Z', c, 4)
                                              for (dx, dy, q, c) in ((-3, -3, (-40, -40, 1), RED), (3, -3, (40, -40, 0), BLUE), (-3, 3, (-40, 40, 0), GOLD), (3, 3, (40, 40, 1), GREEN))],
    text('=', 104, 112, 30), C(156, 100, 36, PURPLE))
art('race_track_facts', panel(G), E(100, 78, 88, 52, None, 18, f'stroke="{ORANGE}"'), E(100, 78, 88, 52, None, 2, f'stroke="{WHITE}" stroke-dasharray="8 6"'),
    P('M100 120 V140', None, 6), P('M100 120 h22 v8 h-22', RED, 3), sum_card(['3 + 7 = 10', '10 - 7 = 3'], 136, 56))
art('racing_car', S(100, 150, 92), P('M10 80 H40 M4 100 H34 M14 120 H40', None, 5, 'stroke="#9AA3AD"'),
    P('M44 132 L44 110 L80 104 L96 84 L130 84 L142 100 L186 108 L192 132 Z', RED), R(116, 70, 10, 16, INK, sw=0), R(108, 64, 30, 8, INK, rx=2, sw=0),
    C(140, 116, 14, WHITE, 3), boxed(['1'], 126, 104, 28, 24, 18), C(76, 134, 16, INK), C(162, 134, 16, INK), C(76, 134, 6, GREY, 0), C(162, 134, 6, GREY, 0))
art('rain_card_one', S(100, 184, 70), R(30, 16, 140, 164, '#DCEBFA', rx=14), thing('cloud', 100, 70, .5), *[drop(x, y, 8) for x, y in ((70, 122), (100, 140), (130, 122), (86, 160), (116, 160))])
art('rain_card_two', S(100, 184, 70), R(30, 16, 140, 164, '#E7E0F7', rx=14), thing('rain', 100, 96, .64))
art('raincoat_green', body('raincoat').replace(GOLD, GREEN))
alias('raincoat_yellow', 'raincoat')
art('raincoat_icon', tile_icon('raincoat', SKY))
art('raindrops_2', rain_cloud(2))
art('raindrops_6', rain_cloud(6))
art('raindrops_eight', rain_cloud(8))
art('rainy_day', R(0, 0, 200, 150, '#C9D3DD', sw=0), R(0, 150, 200, 50, '#7FA37F', sw=0), E(150, 168, 34, 8, B, 3),
    P('M20 20 l-6 14 M60 40 l-6 14 M170 30 l-6 14 M40 90 l-6 14 M180 90 l-6 14 M30 140 l-6 14', None, 4, f'stroke="{BLUE}"'),
    thing('umbrella', 104, 46, .5), who_('zola', 96, 186, .74, arms='reach', shirt=GOLD))
art('repeats', pat([('c', RED), ('s', BLUE)] * 3))
art('review_shapes_positions', S(100, 186, 92), sh('t', 52, 52, 32, GOLD), sh('c', 148, 52, 30, RED), R(28, 140, 48, 38, TAN, sw=4) + C(52, 122, 18, RED), thing('heart_symmetrical', 148, 144, .4))
art('river_long', panel(G), P('M12 60 Q44 26 80 70 T170 80 T188 120', None, 34, f'stroke="{INK}" stroke-linecap="butt"'), P('M12 60 Q44 26 80 70 T170 80 T188 120', None, 26, f'stroke="{B}" stroke-linecap="butt"'),
    tree_m(40, 176, 60), tree_m(160, 180, 52))
alias('road_sign_triangle', 'yield_sign')
art('rods_4_tens_7_ones', S(100, 182, 92), *[ten_rod(22 + 22 * i, 50) for i in range(4)], *[R(126 + (i % 3) * 18, 110 + (i // 3) * 18 - 18 * (i > 5), 12, 12, B, sw=3) for i in range(7)])
art('safety_items', S(100, 186, 92), thing('helmet', 54, 56, .36), thing('plaster', 146, 56, .36), thing('sunhat', 54, 146, .36), thing('stop_sign', 146, 146, .36))
alias('sandwich_half_triangle', 'sandwich_triangle')
art('sandwich_halves_equal', sandwich_cut(False, True))
art('sandwich_halves_unequal', sandwich_cut(False, False))
art('scarf_and_sock', S(100, 186, 92), scarf_m(100, 58, 164), thing('sock', 100, 136, .48))
art('scarf_long', S(100, 130, 92), scarf_m(100, 100, 168))
art('scarf_short', S(100, 130, 40), scarf_m(100, 100, 60))
alias('school day', 'school_day')
alias('school_bag', 'backpack')
art('school_bag_full', S(100, 182, 70), R(70, 26, 20, 50, BLUE, rx=2, sw=4), R(92, 18, 20, 58, GOLD, rx=2, sw=4), R(114, 30, 18, 46, GREEN, rx=2, sw=4), thing('backpack', 100, 112, .72))
art('school_bus_trip', S(100, 124, 92), thing('toy_bus', 100, 66, .54), sum_card(['50 + 36 = 86'], 140, 44))
art('school_lerato', S(100, 136, 92), thing('school', 100, 72, .62), name_card('Lerato', 150))
art('school_sipho', S(100, 136, 92), thing('school', 100, 72, .62), name_card('Sipho', 150))
art('school_six_classrooms', S(100, 184, 96), P('M6 58 L100 22 L194 58 Z', RED), R(12, 58, 176, 122, '#FFE9B8'),
    *[R(18 + (i % 3) * 58, 66 + (i // 3) * 56, 50, 48, WHITE, rx=4, sw=3) + R(22 + (i % 3) * 58, 72 + (i // 3) * 56, 18, 42, BROWN, sw=3) + R(46 + (i % 3) * 58, 74 + (i // 3) * 56, 18, 16, B, sw=3)
      for i in range(6)])
art('seesaw_dog_cat', my_seesaw(dog_m(0, 0, .9), cat_m(0, 0, .7), 1))
art('seesaw_heavy_light', my_seesaw(brick_m(0, -10, 50, 26) + brick_m(0, -36, 50, 26), thing('feather', 0, -40, .24), 1))
art('seven_hundreds', pv('HTO', '725', 0))
art('seven_ones', pv('HTO', '257', 2))
art('seven_symbol_and_word', S(100, 172, 84), R(10, 46, 70, 110, '#FFE08A', rx=12), boxed(['7'], 10, 46, 70, 110, 80), text('=', 100, 112, 30),
    card(['seven'], 120, 66, 74, 70, col='#EAF6FF', size=26))
art('shaded_one_third', S(100, 176, 70), frac_circle(3, 1, 100, 100, 70, GREEN, WHITE))
alias('sharp_knife', 'knife')
alias('sharp_scissors', 'scissors')
art('shell_groups_four_seven_nine', group_boxes([4, 7, 9], shell_m, cols=2))
art('shells_eleven', S(100, 184, 92), items_in(11, lambda x, y, r: shell_m(x, y, r), cols=4))
art('shells_fifteen', S(100, 184, 92), items_in(15, lambda x, y, r: shell_m(x, y, r), cols=5))
art('shirt_big', S(100, 176, 80), shirt_m(100, 104, 1.3, SKY, 4))
art('shirt_small', S(100, 176, 40), shirt_m(100, 140, .55, SKY, 3))
art('shirt_buttons_seven', S(100, 182, 80), shirt_m(100, 106, 1.36, '#FFD2B0', 7))
art('shoe_1', S(100, 150, 60), mini_shoe(100, 120, 3))
art('shoe_big', S(100, 156, 84), mini_shoe(100, 124, 4.4, NIGHT))
art('shoe_small', S(100, 156, 40), mini_shoe(100, 140, 1.6, NIGHT))
art('shoe_left', S(100, 150, 92), C(54, 116, 40, '#FFE08A', 0), mini_shoe(54, 124, 2.2, RED), mini_shoe(146, 124, 2.2, RED))
art('shoe_right', S(100, 150, 92), C(146, 116, 40, '#FFE08A', 0), mini_shoe(54, 124, 2.2, RED), mini_shoe(146, 124, 2.2, RED))
art('shoes_2', S(100, 150, 80), mini_shoe(60, 120, 2), mini_shoe(140, 120, 2))
art('shoes_3', S(100, 150, 92), mini_shoe(40, 120, 1.5), mini_shoe(100, 120, 1.5), mini_shoe(160, 120, 1.5))
art('shoes_four_two', group_boxes([4, 2], lambda x, y, r: mini_shoe(x, y, r / 12, PURPLE), cols=1, rmax=24))
art('shoes_three_three', group_boxes([3, 3], lambda x, y, r: mini_shoe(x, y, r / 12, PURPLE), cols=1, rmax=24))
art('shoes_on_floor', room(), thing('bed', 70, 112, .5), mini_shoe(126, 174, 1.2, RED), mini_shoe(170, 174, 1.2, RED), arrow(148, 118, 148, 150, RED, 5))
art('shoes_ten_pairs', S(100, 184, 92), *[mini_shoe(28 + 36 * (i % 5), 62 + 74 * (i // 5), .9, [RED, BLUE][i // 5]) + mini_shoe(28 + 36 * (i % 5), 84 + 74 * (i // 5), .9, [RED, BLUE][i // 5]) for i in range(10)])
art('shop_big_prices', S(100, 186, 92), thing('shop', 100, 52, .44), thing('bread', 40, 128, .28), thing('cereal_box', 100, 124, .3), thing('milk_bottle', 160, 124, .3),
    tag('R18', 40, 170), tag('R45', 100, 170), tag('R22', 160, 170))
art('shorter', S(100, 182, 92), R(40, 20, 70, 160, BROWN), C(98, 104, 5, GOLD, 3), thing('teddy', 150, 150, .3))
art('taller', S(100, 182, 92), R(30, 56, 56, 124, BROWN), C(76, 124, 4, GOLD, 3), thing('giraffe', 140, 100, .8))
art('six, five, four', bar_card(['6', '5', '4']))
art('six, sixteen, twenty', bar_card(['6', '16', '20']))
art('skipping_ropes_four', S(100, 184, 92), *[P(f'M30 {44 + 38 * i} Q100 {74 + 38 * i} 170 {44 + 38 * i}', None, 5, f'stroke="{c}"') + R(14, 36 + 38 * i, 18, 12, c, rx=4, sw=3) + R(168, 36 + 38 * i, 18, 12, c, rx=4, sw=3)
                                             for i, c in enumerate((RED, BLUE, GREEN, PURPLE))])
alias('sky_afternoon', 'afternoon_sun')
alias('sky_morning', 'morning_sunrise')
art('sky_evening', R(0, 0, 200, 150, '#F7A26B', sw=0), R(0, 0, 200, 70, '#8C6BB1', sw=0), C(100, 150, 34, '#FF7A45', 4), R(0, 150, 200, 50, '#3E6B4A', sw=0), P('M0 150 H200', None, 4),
    crescent(160, 40, 16), thing('house', 40, 138, .3))
alias('sleeping_night', 'child_sleeping')
alias('sneeze', 'sneeze_elbow')
art('socks_16_in_pairs', socks(8))
art('socks_matching_pair', S(100, 170, 80), thing('sock', 70, 100, .5), thing('sock', 130, 100, .5))
art('socks_odd_pair', S(100, 170, 80), thing('sock', 70, 100, .5), g(80, 50, .5, body('sock').replace(RED, BLUE)))
art('socks_one_pair', S(100, 176, 80), thing('sock', 64, 100, .6), thing('sock', 136, 100, .6))
art('socks_pair', S(100, 176, 80), thing('sock', 72, 104, .56), thing('sock', 128, 104, .56))
art('socks_two_pairs', S(100, 176, 92), *[thing('sock', x, 104, .4) for x in (30, 70)], *[g(x - 40, 64, .4, body('sock').replace(RED, BLUE)) for x in (130, 170)])
art('solid_object', trio('cube', 'tin', 'ball', .4))
art('sorted_leaves_six_stones_four', group_boxes([6, 4], lambda x, y, r: leaf_m(x, y, r) if x < 100 else stone_m(x, y, r), cols=2, rmax=18))
art('spaza_bread_milk', spaza(1), thing('bread', 150, 128, .24), tag('R15', 150, 160), thing('milk_bottle', 52, 126, .26), tag('R20', 52, 160))
art('spaza_shop_prices', spaza(2), R(60, 100, 80, 56, '#2E4A3A', rx=4), boxed(['R12', 'R25'], 60, 100, 80, 56, 18, col=WHITE))
art('spaza_windows_four', spaza(4))
alias('sphere_ball', 'ball')
art('splash_shape', S(100, 176, 70), P('M100 40 Q118 70 140 46 Q138 80 170 84 Q142 100 162 132 Q126 118 116 158 Q100 124 78 150 Q76 116 40 124 Q62 98 34 74 Q70 78 72 46 Q90 72 100 40 Z', B),
    C(160, 50, 7, B, 3), C(44, 150, 6, B, 3))
art('spoon_big', S(100, 182, 50), thing('spoon', 100, 100, .9))
art('spoon_small', S(100, 160, 24), thing('spoon', 100, 130, .36))
art('spoon_icon', tile_icon('spoon', '#E3F1FB'))
art('sport_cricket', tile_icon('cricket_bat', '#DFF3DF'))
art('sport_netball', tile_icon('netball', '#F7E2F0'))
art('sport_rugby', tile_icon('rugby_ball', '#FFF0C8'))
art('sport_soccer', tile_icon('soccer_ball', '#DCEBFA'))
art('stamp', S(100, 172, 80), mini_shoe(100, 140, 3.4, BROWN), P('M30 176 l-14 6 M40 160 l-18 -4 M170 176 l14 6 M160 160 l18 -4', None, 5), arrow(100, 30, 100, 80, RED, 6))
art('stamp_icon', S(100, 182, 70), R(26, 26, 148, 148, '#FDE6CF', rx=24), mini_shoe(100, 116, 2.6, BROWN), P('M40 150 l-10 6 M160 150 l10 6', None, 5), arrow(100, 40, 100, 70, RED, 5))
art('stand_about_700_people', R(4, 14, 192, 166, '#9AA3AD', rx=6), crowd_rows(12, 24, 180, 12, 9), R(4, 176, 192, 14, G, sw=0))
art('star_groups_seven_ten_thirteen', group_boxes([7, 10, 13], star_m, cols=2))
for _nm, _n, _up in (('steps_back_one', 1, False), ('steps_back_two', 2, False), ('steps_forward_three', 3, True), ('steps_forward_two', 2, True)):
    _col = GREEN if _up else ORANGE
    art(_nm, S(100, 186, 80), R(30, 10, 140, 180, '#F4E7CF', rx=12),
        *[foot(76 + 30 * (i % 2), (160 - 46 * i) if _up else (50 + 46 * i), 1.4) for i in range(_n)],
        arrow(146, 150, 146, 50, _col, 7) if _up else arrow(146, 50, 146, 150, _col, 7))
art('stickers_4', sticker_sheet(4))
art('stickers_8', sticker_sheet(8))
art('stone_flat', S(100, 150, 80), P('M24 140 Q30 110 100 108 Q172 108 178 140 Z', '#A7ADB8'))
art('stone_grey', S(100, 172, 70), stone_m(100, 130, 66))
art('stone_round', S(100, 176, 66), C(100, 110, 62, '#B9A98F'), C(78, 90, 8, '#D8CCB6', 0))
art('stone_small', S(100, 150, 30), stone_m(100, 140, 24, '#C2B8A6'))
art('stopwatch_facts', S(100, 120, 60), stopwatch(100, 70, 44), sum_card(['13 + 6 = 19'], 134, 46))
art('story_big_numbers', S(100, 176, 92), P('M100 50 Q60 34 16 44 L16 166 Q60 156 100 172 Q140 156 184 166 L184 44 Q140 34 100 50 Z', WHITE), P('M100 50 V172', None, 4),
    boxed(['350'], 24, 64, 70, 40, 30), boxed(['+ 150'], 104, 64, 74, 40, 26), boxed(['= ?'], 104, 116, 74, 44, 30))
art('story_sum_shop', S(100, 186, 92), thing('shop', 70, 104, .58), R(136, 40, 50, 50, Y, rx=10) + boxed(['+'], 136, 40, 50, 50, 40), R(136, 106, 50, 50, PK, rx=10) + boxed(['-'], 136, 106, 50, 50, 40))
art('story_think_bubble', S(100, 186, 70), who_('lebo', 70, 186, .8, arms='face'), C(118, 90, 5, WHITE, 3), C(128, 74, 8, WHITE, 3), E(150, 40, 44, 30, WHITE), boxed(['+ or -'], 108, 20, 84, 40, 24))
art('straight_sides', S(100, 172, 92), sh('s', 40, 100, 26, BLUE), sh('t', 100, 98, 30, GOLD), R(134, 76, 52, 48, GREEN, sw=4))
alias('straight sides', 'straight_sides')
art('straws_three_plus_one', straws(3, 1))
art('straws_three_plus_two', straws(3, 2))
art('street_scene', town())
art('summer_holiday', body('beach'))
art('sun_and_raindrop', S(100, 172, 92), sun_m(70, 90, 44), drop(160, 130, 14))
art('sun_card_one', S(100, 184, 70), R(30, 16, 140, 164, '#FFF2C2', rx=14), sun_m(100, 98, 38))
art('sun_card_two', S(100, 184, 70), R(30, 16, 140, 164, '#FFE1CC', rx=14), thing('sun', 100, 98, .56))
art('sun_morning_afternoon_evening', R(6, 30, 60, 120, '#FFD9A8', rx=8), R(70, 30, 60, 120, SKY, rx=8), R(134, 30, 60, 120, NIGHT, rx=8),
    sun_m(36, 120, 12), P('M6 134 H66', None, 3), sun_m(100, 66, 14), crescent(164, 70, 16), stars([(148, 112), (180, 116)], 4))
art('sunflower_seeds', S(100, 182, 84), *[E(ri(100 + 66 * math.cos(i * .524)), ri(100 + 66 * math.sin(i * .524)), 16, 10, GOLD, 3) for i in range(12)], C(100, 100, 58, '#7A4E2D'),
    P(''.join(f'M{ri(100 + 4.6 * math.sqrt(i) * math.cos(i * 2.4))} {ri(100 + 4.6 * math.sqrt(i) * math.sin(i * 2.4))}h0' for i in range(1, 140)), None, 4, f'stroke="{GOLD}"'))
alias('swimming_pool', 'pool')
art('table_apple_plate_cup', S(100, 186, 92), R(10, 120, 180, 14, BROWN, rx=4), P('M24 134 V184 M176 134 V184', None, 8), E(76, 114, 40, 8, WHITE), apple(76, 96, 18), thing('cup', 146, 90, .34))
for _c, _d in ((5, 7), (7, 5)):
    art(f'table_cats_{_c}_dogs_{_d}', S(100, 176, 92), R(20, 30, 160, 140, WHITE, rx=10), P('M20 100 H180 M100 30 V170', None, 4), cat_m(64, 92, .7), dog_m(64, 162, .7),
        boxed([str(_c)], 100, 30, 80, 70, 44), boxed([str(_d)], 100, 100, 80, 70, 44))
art('table_five_hand_spans', S(100, 186, 92), R(10, 120, 180, 14, BROWN, rx=4), P('M24 134 V184 M176 134 V184', None, 8),
    *[P(f'M{14 + 34 * i} 112 Q{31 + 34 * i} 92 {48 + 34 * i} 112', None, 4, f'stroke="{RED}"') + boxed([str(i + 1)], 14 + 34 * i, 66, 34, 30, 22) for i in range(5)])
art('take_away', S(100, 160, 92), *[apple(28 + 36 * i, 110, 15) for i in range(5)], P('M120 92 L152 128 M152 92 L120 128 M156 92 L188 128 M188 92 L156 128', None, 6, f'stroke="{RED}"'))
art('takkies', S(100, 156, 92), mini_shoe(60, 124, 2.4, GREEN), mini_shoe(146, 124, 2.4, GREEN), P('M38 104 l10 6 M48 100 l10 6 M124 104 l10 6 M134 100 l10 6', None, 3, f'stroke="{WHITE}"'))
art('tape_measure', S(100, 170, 90), R(60, 140, 130, 20, Y, sw=4), P(''.join(f'M{70 + 12 * k} 140v8' for k in range(10)), None, 2.5), C(62, 120, 50, ORANGE), C(62, 120, 16, GREY, 4))
for _n in ('18', '71', '81'):
    art('taxi_' + _n, S(100, 156, 90), minibus(100, 106, 1, _n))
for _t, _sl, _c in (('eagles', 'eagle', BLUE), ('lions', 'lion', GOLD), ('zebras', 'zebra', GREEN)):
    art('team_' + _t, S(100, 186, 70), P('M30 20 H170 V90 Q170 150 100 180 Q30 150 30 90 Z', _c), P('M44 32 H156 V90 Q156 138 100 164 Q44 138 44 90 Z', WHITE, 3), thing(_sl, 100, 92, .56))
art('teddy_big', S(100, 184, 80), thing('teddy', 100, 96, .88))
art('teddy_medium', S(100, 170, 56), thing('teddy', 100, 120, .52))
art('teddy_small', S(100, 160, 30), thing('teddy', 100, 140, .24))
alias('thabo', 'thabo_boy')
art('thabo_behind_tree', panel(SKY), ground(G, 160), who_('jabu', 122, 180, .56), P('M78 182 L84 70 L112 70 L118 182 Z', BROWN), E(98, 50, 74, 40, GREEN))
art('thabo_in_tree', panel(SKY), ground(G, 160), tree_m(100, 182, 170), who_('jabu', 100, 112, .52, arms='up', legs='sit'))
art('thabo_next_to_tree', panel(SKY), ground(G, 160), tree_m(70, 182, 170), who_('jabu', 150, 180, .7, arms='wave'))
art('the blue group', S(100, 182, 92), R(8, 40, 88, 130, WHITE, rx=12, sw=4), R(104, 40, 88, 130, '#FFE08A', rx=12, sw=4),
    *[R(24 + (i % 2) * 34, 60 + (i // 2) * 34, 26, 26, RED, sw=3) for i in range(6)], *[R(120 + (i % 2) * 34, 60 + (i // 2) * 34, 26, 26, BLUE, sw=3) for i in range(6)])
art('the bucket', S(100, 182, 92), bucket_m(76, 120, 1.1, .7), thing('mug', 164, 150, .28))
art('the door', S(100, 186, 92), R(18, 16, 76, 168, BROWN), C(80, 104, 5, GOLD, 3), R(118, 70, 70, 70, B), P('M153 70 V140 M118 105 H188', None, 4))
art('three hours', S(100, 150, 92), clockface(48, 100, 40), hands_at(48, 100, 40, 2, 0), arrow(94, 100, 108, 100, RED, 5), clockface(152, 100, 40), hands_at(152, 100, 40, 5, 0))
art('three litres', S(100, 186, 60), bucket_m(100, 116, 1.5, .5))
art('three quarters', sq(4, 3))
art('three, five, seven', bar_card(['3', '5', '7']))
art('tile_black', S(100, 176, 70), R(30, 30, 140, 140, INK, rx=6))
art('tile_white', S(100, 176, 70), R(30, 30, 140, 140, WHITE, rx=6))
art('tin_left_of_ball', S(100, 168, 92), thing('tin', 56, 104, .44), ball_m(150, 132, 30, RED))
art('tin_right_of_ball', S(100, 168, 92), ball_m(50, 132, 30, RED), thing('tin', 144, 104, .44))
alias('tin_round', 'tin')
art('tin_top_view', S(100, 172, 92), thing('tin', 50, 100, .44), arrow(92, 100, 110, 100, RED, 5), C(152, 100, 36, '#C8CED6'), C(152, 100, 28, None, 3))
art('tools', S(100, 186, 92), thing('spade', 40, 100, .6), thing('ladder', 100, 100, .6), thing('tape_measure', 160, 116, .4))
art('tower_eleven_blocks', tower(11))
art('tower_seven_blocks', tower(7, RED))
art('town_story', town('shop'))
art('toy_ball_blue', S(100, 168, 60), ball_m(100, 110, 50, BLUE))
art('toy_ball_green', S(100, 168, 60), ball_m(100, 110, 50, GREEN))
art('toy_ball_red', S(100, 168, 60), ball_m(100, 110, 50, RED))
art('toy_car_blue', S(100, 148, 84), toy_car_m(100, 110, 2, BLUE))
art('toy_car_red', S(100, 148, 84), toy_car_m(100, 110, 2, RED))
art('toys_box_eight', S(100, 186, 92), ball_m(40, 72, 16, RED), toy_car_m(84, 74, .6, BLUE), mini('star', 128, 66, 16, GOLD), ball_m(166, 70, 14, GREEN),
    R(30, 92, 26, 26, PURPLE, sw=4), mini('block', 82, 104, 14, ORANGE), ball_m(122, 104, 14, BLUE), toy_car_m(162, 106, .5, GREEN), R(18, 116, 164, 64, '#E06C4C', rx=8))
art('toys_red_four_blue_three', group_boxes([4, 3], lambda x, y, r: ball_m(x, y, r, RED) if x < 100 else ball_m(x, y, r, BLUE), cols=2, rmax=22))
art('train_long', S(100, 140, 96), *[R(8 + 38 * i, 88, 34, 34, [GOLD, GREEN, B, PK][i % 4], rx=4) + C(18 + 38 * i, 126, 6, INK) + C(32 + 38 * i, 126, 6, INK) for i in range(4)],
    P('M160 122 L160 80 L174 80 L174 66 L182 66 L182 80 L194 88 L194 122 Z', RED), C(170, 126, 7, INK), C(186, 126, 7, INK), P('M4 133 H196', None, 4))
art('transport_bus', tile_icon('toy_bus', '#FFF0C8'))
art('transport_car', tile_icon('car', '#DCEBFA'))
art('transport_taxi', S(100, 182, 70), R(26, 26, 148, 148, '#E3F4E3', rx=24), minibus(100, 104, .76))
art('transport_walk', tile_icon('walk', '#F7E2F0'))
for _n in (6, 8, 10, 12, 16, 20):
    art(f'tray_eggs_{_n}', egg_tray(_n))
art('treasure_map_classroom', S(100, 190, 80), R(10, 10, 180, 180, '#F4E7CF', rx=10),
    *[R(x, y, 30, 20, TAN, rx=3, sw=3) for x, y in ((22, 30), (64, 30), (22, 70), (64, 70), (150, 120))],
    *[foot(110, 166 - 30 * i, .55) for i in range(3)], foot(132, 82, .55, 90), foot(158, 82, .55, 90), cross(174, 60, 10), R(24, 150, 30, 30, GREEN, sw=4))
art('tree_short', S(100, 182, 50), tree_m(100, 182, 80))
art('tree_tall', S(100, 186, 60), tree_m(100, 186, 176))
art('tub_big', S(100, 174, 90), P('M18 64 L182 64 L164 170 L36 170 Z', BLUE), E(100, 64, 82, 14, '#9BD8F5'))
art('tubs_20_of_50', S(100, 190, 92), *[P(f'M{14 + 36 * (i % 5)} {26 + 40 * (i // 5)}h28l-3 22h-22Z', [BLUE, GREEN, PURPLE, ORANGE][i // 5], 3) + P(f'M{19 + 36 * (i % 5)} {24 + 40 * (i // 5)}h18', None, 6, f'stroke="{[RED, GOLD, PK, B][i // 5]}" stroke-dasharray="0 6"') for i in range(20)])
alias('tweet', 'bird_singing')
art('twelve, sixteen, nineteen', bar_card(['12', '16', '19']))
art('twenty first', re.sub(r'<g class="w"[^>]*></g>', '', calendar('', 2, 31, {21: GOLD}, col=BLUE)))
art('two fifths', S(100, 166, 80), frac_rect(5, 2, 20, 60, 160, 84, ORANGE, WHITE))
art('two left over', share(5, 4, 2))
art('two_circles', S(100, 160, 90), C(56, 104, 38, '#F6D7A7'), C(56, 104, 28, CREAM, 0), C(144, 104, 38, '#F6D7A7'), C(144, 104, 28, CREAM, 0))
art('two_squares', S(100, 160, 90), R(16, 64, 76, 76, '#F6D7A7', rx=4), R(26, 74, 56, 56, CREAM, sw=0), R(108, 64, 76, 76, '#F6D7A7', rx=4), R(118, 74, 56, 56, CREAM, sw=0))
art('two_triangles', sandwich_cut(True))
art('two_jugs_one_litre', g(-22, 46, .7, jug(.9, 100, 176, 130, 80)), g(52, 46, .7, jug(.9, 100, 176, 130, 80)), tag('1 L', 54, 40, 56), tag('1 L', 128, 40, 56))
art('two_ones', pv('TO', '32', 1))
art('two_tens', pv('TO', '23', 0))
art('two_plates_equal', share(2, 3, 0))
art('two_ten_frames_full', S(100, 182, 92), ten_frame(10, 25, 30, 150, RED), ten_frame(10, 25, 110, 150, BLUE))
alias('tying_shoes', 'tie_shoes')
art('umbrella_big', S(100, 186, 80), thing('umbrella', 100, 100, .92))
art('umbrella_small', S(100, 170, 34), thing('umbrella', 100, 136, .34))
art('unit_moon', unit_row('m'))
art('unit_sun_moon', unit_row('sm'))
art('unit_sun_moon_moon', unit_row('smm'))
art('veg_group_three', S(100, 184, 90), R(14, 40, 172, 130, WHITE, rx=14, sw=4), thing('carrot', 48, 104, .3), thing('cabbage', 100, 104, .3), thing('potato', 152, 108, .3))
art('walk_to_school', panel(SKY), ground(G, 150), P('M12 172 H188', None, 18, 'stroke="#BFBFBF"'), thing('school', 146, 104, .44), who_('sipho', 54, 180, .62, legs='walk', arms='down'))
art('walking_to_school', panel('#FFD9A8'), sun_m(160, 120, 18), ground(G, 140), P('M12 172 H188', None, 18, 'stroke="#D8C7A8"'), who_('zola', 70, 182, .7, legs='walk'))
art('wall_about_1000_bricks', S(100, 190, 92), wall_rows(12, 22, 176, 34, 4.6, 7))
art('washing_line_dresses_skirts', panel(SKY), P('M12 30 H188 M12 116 H188', None, 3), thing('dress', 64, 70, .42), thing('dress', 136, 70, .42),
    *[thing('skirt', 34 + 44 * i, 146, .32) for i in range(4)])
art('waste_boxes_pile', S(100, 186, 92), thing('cereal_box', 50, 110, .5), thing('cereal_box', 92, 120, .4), thing('tin', 136, 136, .3), thing('tin', 166, 140, .26),
    ball_m(140, 86, 16, RED), ball_m(170, 96, 12, BLUE))
alias('water_tank', 'rain_tank')
alias('week_calendar_seven_days', 'week_calendar')
art('week_school_weekend', S(100, 176, 92), *[R(14 + 35 * i, 40, 32, 48, B, rx=6, sw=4) + boxed([d], 14 + 35 * i, 40, 32, 48, 26) for i, d in enumerate('MTWTF')],
    *[R(66 + 36 * i, 116, 32, 48, '#C9F0C9', rx=6, sw=4) + boxed([d], 66 + 36 * i, 116, 32, 48, 26) for i, d in enumerate('SS')])
art('wheelbarrow', wheelbarrow())
art('wheelbarrow_bricks_seven', wheelbarrow(*[brick_m(x, y) for x, y in ((40, 80), (76, 80), (112, 80), (148, 80), (58, 64), (94, 64), (130, 64))]))
art('wood_planks', S(100, 170, 92), *[R(14 + 4 * i, 64 + 22 * i, 172 - 8 * i, 18, ['#D9A066', '#C98B4E'][i % 2], rx=3, sw=4) + P(f'M{30 + 10 * i} {73 + 22 * i} h40 M{110 + 4 * i} {73 + 22 * i} h30', None, 2, 'opacity=".5"') for i in range(4)])
alias('yoghurt_cup', 'yoghurt')
art('zanele', S(100, 186, 60), who_('lebo', 100, 186, .92, skin=SKIN2, shirt=GOLD))
art('zebra_stripes', R(10, 10, 180, 180, WHITE, rx=14), P(''.join(f'M{14 + 26 * i} 10 Q{30 + 26 * i} 60 {16 + 26 * i} 100 Q{2 + 26 * i} 140 {20 + 26 * i} 190' for i in range(7)), None, 12),
    R(10, 10, 180, 180, None, rx=14))
