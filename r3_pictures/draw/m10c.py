# Grades R-3 maths pictures, batch 10c (2026-12 maths packs): counting.
# Counters, beads, ten frames, base ten, sticks, groups, dots, tallies,
# jars, bags, plates, eggs, hands, charts, calendars, clocks and money.
# Every counted thing is drawn one by one, so the count in a picture is
# exactly the count its name gives.
from sk import *
from g_shapes import clockface, hands_at, shp, clock_pic
from g_maths import groups
from numwords import U, T, words_to_int
from content import words, pack
import math

NW = dict(U)
NW.update(T)
TRAY = '#D9B48A'
GLASS = '#EAF6FD'
WOOD = '#E3A75F'
VET = '#D9954A'


def num(w):
    if w.isdigit():
        return int(w)
    return NW.get(w, words_to_int(w))


def r1(v):
    return round(v, 1)


def rings(pts, r, fill, sw=3):
    """Many same circles as one path (keeps the file small)."""
    r = r1(r)
    d = ''.join(f'M{r1(x - r):g} {r1(y):g}a{r:g} {r:g} 0 1 0 {r1(2 * r):g} 0a{r:g} {r:g} 0 1 0 {r1(-2 * r):g} 0' for x, y in pts)
    return P(d, fill, sw) if pts else ''


def capdots(groups, d, ink=3):
    """Round dots as zero-length strokes: groups is [(colour, [(x, y)])].
    One outline layer under one layer per colour; very small files."""
    allp = [p for _, ps in groups for p in ps]
    if not allp:
        return ''
    def seg(ps):
        out, px, py = '', None, None
        for x, y in ps:
            x, y = r1(x), r1(y)
            out += f'M{x:g} {y:g}h0' if px is None else f'm{r1(x - px):g} {r1(y - py):g}h0'
            px, py = x, y
        return out
    o = P(seg(allp), None, r1(d + ink))
    for c, ps in groups:
        if ps:
            o += P(seg(ps), None, r1(d - ink * .2), f'stroke="{c}"')
    return o


def layout(n, box, maxr=30, cols=None, fill=.42):
    """n spots in a grid inside box=(x, y, w, h): returns ([(x, y)], r)."""
    x0, y0, w, hh = box
    best = None
    for c in ([cols] if cols else range(1, n + 1)):
        rows = -(-n // c)
        cell = min(w / c, hh / rows)
        if best is None or cell > best[0] + .01:
            best = (cell, c, rows)
    cell, c, rows = best
    r = min(maxr, cell * fill)
    pts = []
    for i in range(n):
        rr, cc = divmod(i, c)
        inrow = min(c, n - rr * c)
        pts.append((r1(x0 + w / 2 + (cc - (inrow - 1) / 2) * cell), r1(y0 + hh / 2 + (rr - (rows - 1) / 2) * cell)))
    return pts, r


# ---------------------------------------------------------------- icons
def ic(kind, x, y, r, col=None):
    """A small countable thing centred at (x, y), about r across from the middle."""
    x, y, r = r1(x), r1(y), r1(r)
    sw = r1(max(2.5, min(5, r * .3)))
    q = lambda a, b: f'{r1(x + a * r):g} {r1(y + b * r):g}'
    if kind in ('apple', 'gapple'):
        c = col or (GREEN if kind == 'gapple' else RED)
        return (C(x, r1(y + r * .1), r1(r * .9), c, sw) + P(f'M{q(0, -.75)}L{q(.2, -1.2)}', None, sw)
                + P(f'M{q(.15, -.8)}Q{q(.65, -1.3)} {q(.95, -.9)}Q{q(.55, -.6)} {q(.15, -.8)}Z', GREEN, r1(sw * .7)))
    if kind == 'orange':
        return C(x, y, r1(r * .92), col or ORANGE, sw) + P(f'M{q(0, -.9)}Q{q(.4, -1.3)} {q(.7, -1.1)}Q{q(.4, -.8)} {q(0, -.9)}Z', DGREEN, r1(sw * .7))
    if kind == 'marble':
        return C(x, y, r1(r * .9), col or SKY, sw) + P(f'M{q(-.45, -.1)}Q{q(-.45, -.45)} {q(-.1, -.45)}', None, r1(sw * .8), 'stroke="#FFFFFF"')
    if kind == 'bean':
        return E(x, y, r1(r * .95), r1(r * .62), col or '#B5573C', sw)
    if kind == 'seed':
        return E(x, y, r1(r * .6), r1(r * .9), col or CREAM, sw)
    if kind == 'counter':
        return C(x, y, r1(r * .92), col or RED, sw)
    if kind == 'dot':
        return C(x, y, r1(r * .6), col or INK, 0)
    if kind == 'cookie':
        return C(x, y, r1(r * .92), col or TAN, sw) + P(f'M{q(-.35, -.2)}h0M{q(.3, -.3)}h0M{q(0, .35)}h0', None, r1(sw * 1.4), f'stroke="{BROWN}"')
    if kind == 'vetkoek':
        return P(f'M{q(-1, .45)}Q{q(-1, -.75)} {q(0, -.75)}Q{q(1, -.75)} {q(1, .45)}Z', col or VET, sw)
    if kind == 'mielie':
        return (E(x, r1(y - r * .2), r1(r * .4), r1(r * .85), col or GOLD, r1(sw * .8))
                + P(f'M{q(0, 1)}Q{q(-.85, .75)} {q(-.6, -.35)}Q{q(-.15, .25)} {q(0, 1)}ZM{q(0, 1)}Q{q(.85, .75)} {q(.6, -.35)}Q{q(.15, .25)} {q(0, 1)}Z', GREEN, r1(sw * .7)))
    if kind == 'crayon':
        return P(f'M{q(-.3, 1)}L{q(-.3, -.5)}L{q(0, -1)}L{q(.3, -.5)}L{q(.3, 1)}Z', col or RED, sw)
    if kind == 'stone':
        return P(f'M{q(-1, .3)}Q{q(-.9, -.6)} {q(-.1, -.65)}Q{q(1, -.6)} {q(.95, .25)}Q{q(.8, .65)} {q(0, .62)}Q{q(-1, .65)} {q(-1, .3)}Z', col or DGREY, sw)
    if kind == 'shell':
        return (P(f'M{q(0, .8)}L{q(-1, -.2)}Q{q(0, -1.3)} {q(1, -.2)}Z', col or PK, sw)
                + P(f'M{q(0, .8)}L{q(0, -.7)}M{q(0, .8)}L{q(-.5, -.6)}M{q(0, .8)}L{q(.5, -.6)}', None, r1(sw * .6)))
    if kind == 'pear':
        return P(f'M{q(0, -1)}Q{q(-.4, -.9)} {q(-.4, -.2)}Q{q(-.95, .2)} {q(-.6, .8)}Q{q(0, 1.15)} {q(.6, .8)}Q{q(.95, .2)} {q(.4, -.2)}Q{q(.4, -.9)} {q(0, -1)}Z', col or '#B5D94A', sw)
    if kind == 'banana':
        return P(f'M{q(-1, -.5)}Q{q(-.6, .9)} {q(1, .2)}Q{q(-.2, .3)} {q(-.55, -.7)}Z', col or GOLD, sw)
    if kind == 'mango':
        return P(f'M{q(-.9, 0)}Q{q(-.9, -1)} {q(.1, -.8)}Q{q(1, -.5)} {q(.8, .4)}Q{q(.4, 1)} {q(-.3, .8)}Q{q(-.9, .6)} {q(-.9, 0)}Z', col or ORANGE, sw)
    if kind == 'bead':
        return C(x, y, r1(r * .9), col or PURPLE, sw) + C(x, y, r1(r * .22), INK, 0)
    if kind == 'grape':
        return C(x, y, r1(r * .8), col or PURPLE, sw)
    if kind == 'bottletop':
        return C(x, y, r1(r * .9), col or RED, sw) + C(x, y, r1(r * .55), None, r1(sw * .6), 'opacity=".5"')
    if kind == 'spoon':
        return E(x, r1(y - r * .45), r1(r * .4), r1(r * .55), col or GREY, sw) + P(f'M{q(0, .1)}L{q(0, 1)}', None, sw)
    if kind == 'fork':
        return P(f'M{q(-.35, -1)}L{q(-.35, -.4)}Q{q(-.35, -.1)} {q(0, -.1)}Q{q(.35, -.1)} {q(.35, -.4)}L{q(.35, -1)}M{q(0, -1)}L{q(0, 1)}', None, sw)
    if kind == 'cake':
        return (R(r1(x - r * .8), r1(y - r * .2), r1(r * 1.6), r1(r), col or PK, rx=r1(r * .2), sw=sw) + P(f'M{q(-.8, .25)}L{q(.8, .25)}', None, r1(sw * .7))
                + P(f'M{q(0, -.25)}L{q(0, -.7)}', None, sw) + C(x, r1(y - r * .9), r1(r * .18), GOLD, 0))
    if kind == 'plate':
        return E(x, y, r1(r), r1(r * .62), col or WHITE, sw) + E(x, y, r1(r * .62), r1(r * .36), None, r1(sw * .6), f'stroke="{DGREY}"')
    if kind == 'cup':
        return mini('cup', x, y, r * .9, col)
    if kind == 'square':
        return R(r1(x - r * .8), r1(y - r * .8), r1(r * 1.6), r1(r * 1.6), col or BLUE, sw=sw)
    if kind == 'triangle':
        return P(f'M{q(0, -.9)}L{q(.95, .75)}L{q(-.95, .75)}Z', col or GREEN, sw)
    if kind == 'circle':
        return C(x, y, r1(r * .85), col or GOLD, sw)
    if kind == 'heart':
        return P(f'M{q(0, .85)}C{q(-1.3, 0)} {q(-.7, -1.05)} {q(0, -.4)}C{q(.7, -1.05)} {q(1.3, 0)} {q(0, .85)}Z', col or ROSE, sw)
    if kind == 'fish':
        return (P(f'M{q(-.95, 0)}Q{q(-.2, -1.15)} {q(.55, 0)}Q{q(-.2, 1.15)} {q(-.95, 0)}ZM{q(.5, 0)}L{q(1, -.5)}L{q(1, .5)}Z', col or ORANGE, sw)
                + C(r1(x - r * .45), r1(y - r * .12), r1(r * .1), INK, 0))
    if kind == 'ball':
        return C(x, y, r1(r * .9), col or ORANGE, sw) + P(f'M{q(-.9, 0)}L{q(.9, 0)}M{q(0, -.9)}Q{q(-.5, 0)} {q(0, .9)}M{q(0, -.9)}Q{q(.5, 0)} {q(0, .9)}', None, r1(sw * .6))
    if kind == 'jersey':
        return P(f'M{q(-.35, -.85)}L{q(-1, -.5)}L{q(-1, .2)}L{q(-.6, .2)}L{q(-.6, .9)}L{q(.6, .9)}L{q(.6, .2)}L{q(1, .2)}L{q(1, -.5)}L{q(.35, -.85)}Q{q(0, -.55)} {q(-.35, -.85)}Z', col or RED, sw)
    if kind == 'coat':
        return (P(f'M{q(-.35, -.9)}L{q(-.9, -.55)}L{q(-1, .95)}L{q(1, .95)}L{q(.9, -.55)}L{q(.35, -.9)}Z', col or GOLD, sw)
                + P(f'M{q(0, -.65)}L{q(0, .95)}', None, r1(sw * .7)))
    if kind == 'hat':
        return (E(x, r1(y + r * .45), r1(r), r1(r * .3), col or BLUE, sw)
                + P(f'M{q(-.55, .4)}L{q(-.45, -.6)}Q{q(0, -.9)} {q(.45, -.6)}L{q(.55, .4)}Z', col or BLUE, sw))
    if kind == 'clap':
        return (P(f'M{q(-.75, .9)}L{q(-.75, -.4)}Q{q(-.75, -.95)} {q(-.2, -.95)}Q{q(.05, -.95)} {q(.05, -.4)}L{q(.05, .9)}Z', col or SKIN1, sw)
                + P(f'M{q(-.05, .9)}L{q(-.05, -.4)}Q{q(-.05, -.95)} {q(.4, -.95)}Q{q(.75, -.95)} {q(.75, -.4)}L{q(.75, .9)}Z', col or SKIN1, sw)
                + P(f'M{q(-1, -.95)}l{r1(-r * .2):g} {r1(-r * .2):g}M{q(1, -.95)}l{r1(r * .2):g} {r1(-r * .2):g}', None, r1(sw * .8), f'stroke="{GOLD}"'))
    if kind == 'moon':
        return P(f'M{q(.3, -.9)}A{r1(r * .9)} {r1(r * .9)} 0 1 0 {q(.3, .9)}A{r1(r * .7)} {r1(r * .7)} 0 1 1 {q(.3, -.9)}Z', col or MOONY, sw)
    return mini(kind, x, y, r * .9, col)


def many(kind, n, box, maxr=30, cols=None, col=None, colors=None):
    pts, r = layout(n, box, maxr, cols)
    sw = r1(max(2.5, min(5, r * .3)))
    if kind in ('counter', 'grape', 'circle') and not colors:
        return rings(pts, r * .92, col or {'counter': RED, 'grape': PURPLE, 'circle': GOLD}[kind], sw)
    if kind == 'dot' and not colors:
        return rings(pts, r * .6, col or INK, 0)
    if kind == 'sweet' and not colors:
        k = r1(r * .54)
        ends = ''.join(f'M{r1(x - k):g} {y:g}l{r1(-k * .65):g} {r1(-k * .6):g}v{r1(k * 1.2):g}zM{r1(x + k):g} {y:g}l{r1(k * .65):g} {r1(-k * .6):g}v{r1(k * 1.2):g}z' for x, y in pts)
        return P(ends, col or ROSE, sw) + rings(pts, k, col or ROSE, sw)
    return ''.join(ic(kind, x, y, r, (colors[i] if colors else col)) for i, (x, y) in enumerate(pts))


def hoop(x, y, w, hh, col=BLUE, sw=4):
    """A sorting hoop or a ring drawn round a group."""
    return E(r1(x + w / 2), r1(y + hh / 2), r1(w / 2), r1(hh / 2), None, sw, f'stroke="{col}"')


def paper(x=14, y=14, w=172, hh=172):
    return R(x, y, w, hh, WHITE, rx=6) + P(f'M{x + w - 26} {y + hh}l26 -26', None, 3, 'opacity=".25"')


def sep(x, y1=30, y2=170):
    return P(f'M{x} {y1} L{x} {y2}', None, 4, f'stroke="{DGREY}" stroke-dasharray="6 9"')


def plus(x, y, s=18, sign='+'):
    d = f'M{x - s / 2} {y}h{s}' + (f'M{x} {y - s / 2}v{s}' if sign == '+' else '')
    return P(d, None, 6)


def kid(i):
    return ['boy', 'girl', 'sipho', 'zola', 'neo', 'thandi', 'lebo', 'jabu'][i % 8]


# ---------------------------------------------------------------- groups
def two_groups(a, b, kind='counter', ca=RED, cb=BLUE, box=(12, 30, 176, 140), maxr=24, line=True):
    """a things on the left, b on the right, a dashed line between."""
    x, y, w, hh = box
    half = (w - 16) / 2
    o = many(kind, a, (x, y, half, hh), maxr, col=ca) + many(kind, b, (x + half + 16, y, half, hh), maxr, col=cb)
    return o + (sep(x + w / 2, y + 6, y + hh - 6) if line else '')


def group_grid(sizes, kind='counter', box=(8, 8, 184, 184), cols=None, col=None, ring=BLUE, maxr=18, colors=None, inner=.74, icols=None):
    """Groups of things, each inside its own ring, laid out in a grid."""
    n = len(sizes)
    # cell size of the grid layout: recompute width/height per cell
    x0, y0, w, hh = box
    best = None
    for cc in ([cols] if cols else range(1, n + 1)):
        rows = -(-n // cc)
        cw, ch = w / cc, hh / rows
        sc = min(cw, ch * 1.25)
        if best is None or sc > best[0]:
            best = (sc, cc, rows, cw, ch)
    _, cc, rows, cw, ch = best
    o = ''
    for i, k in enumerate(sizes):
        rr, ci = divmod(i, cc)
        inrow = min(cc, n - rr * cc)
        cx = x0 + w / 2 + (ci - (inrow - 1) / 2) * cw
        cy = y0 + hh / 2 + (rr - (rows - 1) / 2) * ch
        gw, gh = cw - 6, ch - 6
        if ring:
            o += hoop(cx - gw / 2, cy - gh / 2, gw, gh, ring, 3.5)
        iw, ih = gw * inner, gh * inner
        o += many(kind, k, (cx - iw / 2, cy - ih / 2, iw, ih), maxr, cols=icols, col=col, colors=colors[i] if colors else None)
    return o


def circled(n, k, kind, rows=1, maxr=20, col=None, string=False):
    """n things in rows; a ring round the first k (all in the top row)."""
    per = -(-n // rows)
    w = 176
    cell = min(w / per, 120 / rows)
    r = min(maxr, cell * .4)
    hh = cell * rows
    y0 = 100 - hh / 2
    o = ''
    pts = []
    for i in range(n):
        rr, cc = divmod(i, per)
        pts.append((r1(100 + (cc - (per - 1) / 2) * cell), r1(y0 + cell * (rr + .5))))
    if string:
        for rr in range(rows):
            yy = pts[rr * per][1]
            o += P(f'M{100 - per * cell / 2 - 4:.1f} {yy} L{100 + per * cell / 2 + 4:.1f} {yy}', None, 4)
    o += ''.join(ic(kind, x, y, r, col) for x, y in pts)
    xa, xb = pts[0][0] - cell * .5 + 2, pts[k - 1][0] + cell * .5 - 2
    yy = pts[0][1]
    return o + E(r1((xa + xb) / 2), yy, r1((xb - xa) / 2 + 2), r1(cell * .5 + 2), None, 5, f'stroke="{BLUE}"')


def cstrip(n, x, y, w=150, col=RED, cap=10):
    """A strip holder for ten counters with n counters in it."""
    cell = w / cap
    hh = cell + 6
    o = R(r1(x), r1(y), r1(w + 6), r1(hh), '#FFF3DE', rx=6, sw=4)
    o += rings([(r1(x + 3 + cell * (i + .5)), r1(y + hh / 2)) for i in range(n)], r1(cell * .38), col, 3)
    return o


def strips(nfull, extra, cap=10):
    rows = nfull + (1 if extra else 0)
    gap = min(40, 164 / rows)
    w = 150
    y0 = 100 - gap * rows / 2
    o = ''
    for i in range(nfull):
        o += cstrip(10, 22, y0 + i * gap + (gap - w / 10 - 6) / 2, w)
    if extra:
        cell = w / 10
        y = y0 + nfull * gap + gap / 2
        o += rings([(r1(25 + cell * (i + .5)), r1(y)) for i in range(extra)], r1(cell * .38), BLUE, 3)
    return o


def crossed_row(cols, cross=0, box=(12, 40, 176, 120), maxr=22, kind='counter'):
    pts, r = layout(len(cols), box, maxr)
    o = ''.join(ic(kind, x, y, r, c) for (x, y), c in zip(pts, cols))
    for x, y in pts[len(pts) - cross:]:
        k = r1(r * .75)
        o += P(f'M{x - k:g} {y - k:g}l{2 * k:g} {2 * k:g}m0 {-2 * k:g}l{-2 * k:g} {2 * k:g}', None, 5)
    return o


# counters
art('counters_four', S(100, 168, 80), R(24, 52, 152, 100, GREEN, rx=14), many('counter', 4, (40, 66, 120, 72), 22))
for nm in pack(r'counters_([a-z]+)_and_([a-z]+)', lambda m: m[1] in NW and m[2] in NW):
    p = nm.split('_')
    art(nm, two_groups(NW[p[1]], NW[p[3]]))
art('counters_four_two', two_groups(4, 2))
art('counters_two_plus_one', many('counter', 2, (14, 60, 70, 80), 22), plus(100, 100), many('counter', 1, (120, 60, 66, 80), 22, col=BLUE))
art('counters_two_red_two_blue', crossed_row([RED, RED, BLUE, BLUE]))
art('counters_seven_take_one', crossed_row([RED] * 7, 1))
art('counters_six_four_crossed', crossed_row([RED] * 6, 4))
art('counters_six_two_crossed', crossed_row([RED] * 6, 2))
art('counters_six_split', R(10, 26, 180, 66, WHITE, rx=10), many('counter', 3, (18, 34, 70, 50), 14), sep(100, 34, 84), many('counter', 3, (112, 34, 70, 50), 14, col=BLUE),
    R(10, 108, 180, 66, WHITE, rx=10), many('counter', 4, (18, 116, 70, 50), 14), sep(100, 116, 166), many('counter', 2, (112, 116, 70, 50), 14, col=BLUE))
art('counters_15_in_fives', group_grid([5] * 3, cols=3, box=(6, 40, 188, 120)))
art('counters_30_in_fives', group_grid([5] * 6, cols=3))
art('counters_40_in_fives', group_grid([5] * 8, cols=4))
art('counters_70_in_tens', group_grid([10] * 7, cols=3, maxr=9))
art('counters_24_four_groups', group_grid([6] * 4, cols=2))
art('counters_24_two_rows', R(8, 50, 184, 100, WHITE, rx=10), rings([(r1(18 + i * 14.9), y) for y in (78, 122) for i in range(12)], 6.2, RED, 3))
art('counters_rows_5_tens_6', *[cstrip(10, 22, 18 + i * 28, 150) for i in range(5)], rings([(r1(25 + 15 * (i + .5)), 170) for i in range(6)], 5.7, BLUE, 3))
for k in (3, 4, 5):
    art(f'counter_strips_{k}', strips(k, 0))
art('counters_three_strips_four', strips(3, 4))
art('counters_two_strips_seven', strips(2, 7))


# ---------------------------------------------------------------- dots and dot cards
DICE = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, 1), (0, -1), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
        'two_line': [(-1, 0), (1, 0)], 'two_side': [(-1, -1), (-1, 1)], 'four_line': [(-1.5, 0), (-.5, 0), (.5, 0), (1.5, 0)],
        'four_square': [(-1, -1), (1, -1), (-1, 1), (1, 1)]}


def dot_card(key, col=INK):
    o = S(100, 176, 64) + R(36, 24, 128, 148, WHITE, rx=14)
    k = 30 if key != 'four_line' else 26
    return o + rings([(100 + a * k, 98 + b * k) for a, b in DICE[key]], 13, col, 0)


for w, key in (('one', 1), ('two', 2), ('three', 3), ('two_line', 'two_line'), ('two_side', 'two_side'), ('four_line', 'four_line'), ('four_square', 'four_square')):
    art('dot_card_' + w, dot_card(key))


def drawn_dots(a, b, ca=INK, cb=INK):
    return paper(10, 24, 180, 152) + two_groups(a, b, 'dot', ca, cb, (14, 32, 172, 136), 22)


for nm in pack(r'dots_([a-z]+)_and_([a-z]+)', lambda m: m[1] in NW and m[2] in NW):
    p = nm.split('_')
    art(nm, drawn_dots(NW[p[1]], NW[p[3]], INK, BLUE))
for nm in pack(r'drawing_dots_([a-z]+)_(?:and_)?([a-z]+)', lambda m: m[1] in NW and m[2] in NW):
    p = nm.split('_')
    art(nm, drawn_dots(NW[p[2]], NW[p[-1]], INK, RED))
art('dots_5_rows_of_3', paper(), *[rings([(70 + c * 30, 34 + rr * 33) for c in range(3)], 10, INK, 0) for rr in range(5)])
art('array_3_by_6', paper(10, 40, 180, 120), *[rings([(30 + c * 28, 66 + rr * 34) for c in range(6)], 10, RED, 0) for rr in range(3)])
art('dots_three_groups_three', paper(), group_grid([3] * 3, 'dot', box=(16, 50, 168, 100), cols=3, maxr=12))
art('dots_28_in_fours', paper(), group_grid([4] * 7, 'dot', box=(16, 16, 168, 168), cols=4, maxr=11, icols=2))


# ---------------------------------------------------------------- ten frames
for nm in pack(r'ten_frame_(\d+|[a-z]+)', lambda m: m[1].isdigit() or m[1] in NW):
    art(nm, S(100, 150, 80), ten_frame(num(nm[10:]), 25, 70))
art('ten_frame_empty', S(100, 150, 80), ten_frame(0, 25, 70))


def frames(full, extra, w=84):
    n = full + (1 if extra else 0)
    cols = 2
    rows = -(-n // cols)
    gh = min(52, 176 / rows)
    hh = w * .4
    o, grid, red, blue = '', '', [], []
    for i in range(n):
        rr, cc = divmod(i, cols)
        inrow = min(cols, n - rr * cols)
        x = r1(100 + (cc - (inrow - 1) / 2) * (w + 10) - w / 2)
        y = r1(100 + (rr - (rows - 1) / 2) * gh - hh / 2)
        o += R(x, y, w, r1(hh), WHITE, rx=5, sw=4)
        grid += f'M{x} {r1(y + hh / 2)}h{w}' + ''.join(f'M{r1(x + w * k / 5)} {y}v{r1(hh)}' for k in range(1, 5))
        k = 10 if i < full else extra
        for j in range(k):
            r_, c_ = divmod(j, 5)
            (red if i < full else blue).append((x + w / 10 + c_ * w / 5, y + hh / 4 + r_ * hh / 2))
    return o + P(grid, None, 2.5) + capdots([(RED, red), (BLUE, blue)], r1(hh / 2 - 8), 3)


art('ten_frames_3_full_4_dots', frames(3, 4))
art('ten_frames_four_full_seven', frames(4, 7))
art('ten_frames_five_full', frames(5, 0))
art('ten_frames_six_full', frames(6, 0))


def numline(x1, x2, y, lo, hi, step=1, label=None, sw=4):
    n = (hi - lo) // step
    gap = (x2 - x1) / n
    o = P(f'M{x1 - 6} {y}H{x2 + 6}', None, sw) + P(''.join(f'M{r1(x1 + i * gap)} {y - 7}v14' for i in range(n + 1)), None, 3)
    lab = label or (lambda i: i % max(1, n // 5) == 0)
    sz = min(12, gap * .66)
    return o + texts([(str(lo + i * step), r1(x1 + i * gap), y + 10 + sz) for i in range(n + 1) if lab(i)], sz, sw=2)


def hop(x1, x2, y, col=RED):
    return P(f'M{r1(x1)} {y}Q{r1((x1 + x2) / 2)} {r1(y - abs(x2 - x1) * 1.1)} {r1(x2)} {y}', None, 4, f'stroke="{col}"')


art('ten_frames_and_line', ten_frame(7, 25, 20, 150), numline(22, 178, 140, 0, 10, label=lambda i: True), *[hop(22 + 15.6 * i, 22 + 15.6 * (i + 1), 138) for i in range(7)])


# ---------------------------------------------------------------- beads
WR = [RED] * 5 + [WHITE] * 5


def bead_string(cols, y=100, x1=14, x2=186, gap_after=None, gapw=0):
    n = len(cols)
    span = (x2 - x1 - gapw)
    cell = span / n
    r = min(14, cell * .46)
    o = P(f'M{x1 - 4} {y} L{x2 + 4} {y}', None, 4)
    xs = []
    for i in range(n):
        xs.append(x1 + cell * (i + .5) + (gapw if gap_after is not None and i >= gap_after else 0))
    return o + ''.join(C(r1(x), y, r1(r), c, 3.5 if r < 9 else 4) for x, c in zip(xs, cols))


art('bead_string_ten', S(100, 130, 80), bead_string(WR))
art('bead_string_five_three', S(100, 130, 80), bead_string([RED] * 5 + [WHITE] * 3, x1=30, x2=170))
art('bead_string_five_two', S(100, 130, 80), bead_string([RED] * 5 + [WHITE] * 2, x1=34, x2=166))
art('bead_string_three_three', S(100, 130, 80), bead_string([RED] * 3 + [BLUE] * 3, x1=34, x2=166))
art('bead_string_eight_moved', S(100, 130, 80), bead_string([RED] * 5 + [WHITE] * 3 + [RED, RED], gap_after=8, gapw=40, x1=10, x2=190), arrow(84, 60, 40, 60, RED, 5))
art('beads_ten', S(100, 130, 80), bead_string([PURPLE, GOLD] * 5))
art('beads_three_red_two_blue', S(100, 130, 80), bead_string([RED] * 3 + [BLUE] * 2, x1=30, x2=170))
art('beads_red_blue_pattern', S(100, 130, 80), bead_string([RED, BLUE] * 3 + [WHITE], x1=10, x2=190), text('?', r1(10 + 180 / 7 * 6.5), 108, 20, sw=3))
art('beads_red_yellow', S(100, 130, 80), bead_string([RED, GOLD] * 4))
art('beads_red_blue_yellow', S(100, 130, 80), bead_string([RED, BLUE, GOLD, RED, BLUE, WHITE], x1=14, x2=186), text('?', r1(14 + 172 / 6 * 5.5), 108, 20, sw=3))
for nm, c in (('black', '#3A3F52'), ('blue', BLUE), ('green', GREEN), ('red', RED), ('white', WHITE), ('yellow', GOLD)):
    art('bead_' + nm, S(100, 176, 50), P('M20 100 L180 100', None, 6), C(100, 100, 54, c), P('M70 80 Q74 62 92 58', None, 6, 'stroke="#FFFFFF" opacity=".8"'), C(100, 100, 10, INK, 0))
art('bead_groups_nine_six_two', *[bead_string([PURPLE] * n, y, 14, 14 + 172 * n / 9) for n, y in ((9, 50), (6, 100), (2, 150))])
art('bead_groups_twenty_fifteen_ten', *[bead_string(([RED] * 5 + [WHITE] * 5) * 2 if n == 20 else ([RED] * 5 + [WHITE] * 5 + [RED] * 5)[:n], y, 12, 12 + 176 * n / 20) for n, y in ((20, 50), (15, 100), (10, 150))])


def tens_and_ones(tens, ones, hundreds=0):
    """Strings of ten beads (in rows of up to 8), a hundred square, loose beads."""
    o = ''
    rows = -(-tens // 8) if tens else 0
    per = min(8, tens) if tens else 0
    loosew = 26 if ones else 0
    hw = 72 if hundreds else 0
    avail = 184 - loosew - hw
    gx = min(20, avail / max(per, 1))
    hgt = min(150, (180 - 10 * rows) / max(rows, 1))
    x0 = 100 - (per * gx + loosew + hw) / 2
    red, white, lines = [], [], ''
    if hundreds:
        cell = 6.2
        hx, hy = x0 + 3, 100 - 31
        o += R(r1(hx - 3), r1(hy - 3), 68, 68, '#FFF3DE', rx=4, sw=3)
        lines += ''.join(f'M{r1(hx + cell * (i + .5))} {hy}v62' for i in range(10))
        for i in range(10):
            for j in range(10):
                (red if j < 5 else white).append((hx + cell * (i + .5), hy + cell * (j + .5)))
        x0 += hw
    d = 0
    for i in range(tens):
        rr, cc = divmod(i, 8)
        x = r1(x0 + gx * (cc + .5))
        top = 100 - (rows * hgt + (rows - 1) * 10) / 2 + rr * (hgt + 10)
        cell = hgt / 10
        d = min(9, cell * .86)
        lines += f'M{x} {r1(top - 3)}V{r1(top + hgt + 3)}'
        for j in range(10):
            (red if j < 5 else white).append((x, top + cell * (j + .5)))
    o += P(lines, None, 2.5) if lines else ''
    if hundreds and not tens:
        d = 4
    o += capdots([(RED, red[:500 if hundreds else 0] if False else red), (WHITE, white)], max(4.4, d) if not hundreds else 4.6, 2.4)
    if ones:
        lx = x0 + per * gx + loosew / 2 + 4
        cell = min(16, 150 / ones)
        o += capdots([(BLUE, [(lx, 100 + (j - (ones - 1) / 2) * cell) for j in range(ones)])], min(12, cell * .8), 3)
    return o


art('beads_14_tens_6_ones', tens_and_ones(14, 6))
art('beads_eight_tens_four', tens_and_ones(8, 4))
art('beads_sixteen_tens_seven', tens_and_ones(16, 7))
art('beads_six_tens', tens_and_ones(6, 0))
art('beads_hundred_seven_tens_five', tens_and_ones(7, 5, 1))
art('beads_8_in_2', group_grid([4, 4], 'bead', box=(10, 40, 180, 120), cols=2, maxr=16))
art('beads_9_in_3', group_grid([3, 3, 3], 'bead', box=(6, 50, 188, 100), cols=3, maxr=14))
art('beads_9_circled_3', circled(9, 3, 'bead', string=True))
art('beads_9_circled_4', circled(9, 4, 'bead', string=True))
art('beads_groups_of_four_seven', group_grid([4] * 7, 'bead', cols=4, maxr=11))
art('beads_tiles_towel', R(10, 14, 180, 52, WHITE, rx=8), bead_string([RED, GOLD, BLUE] * 3, 40, 22, 178),
    *[R(14 + i * 30, 76, 28, 28, [Y, B][(i + j) % 2], sw=3) + '' for j in range(2) for i in range(6) for _ in [0] if False],
    *[R(18 + i * 28, 76 + j * 28, 28, 28, [Y, B][(i + j) % 2], sw=3) for j in range(2) for i in range(6)],
    R(20, 144, 160, 44, WHITE, rx=4), *[R(20, 148 + k * 10, 160, 5, [RED, BLUE, GOLD][k % 3], sw=0) for k in range(4)], R(20, 144, 160, 44, None, rx=4))


# ---------------------------------------------------------------- tally marks
def tally_w(n):
    return (n // 5) * 56 + (n % 5) * 10 - (6 if n % 5 == 0 else 0)


def tally_c(n, cx, y, hh=46):
    return tally(n, r1(cx - tally_w(n) / 2 + 3), y, hh)


for nm in pack(r'tally_(\d+)'):
    n = int(nm[6:])
    art(nm, S(100, 160, 70), tally_c(n, 100, 76))


def tally_row(icon, n, y, hh=40):
    return icon + tally(n, 70, r1(y - hh / 2), hh)


art('tally_apples_7', R(10, 50, 180, 100, WHITE, rx=10), ic('apple', 40, 100, 20), tally(7, 76, 78))
art('tally_mango_10', R(10, 50, 180, 100, WHITE, rx=10), ic('mango', 38, 100, 20), tally(10, 72, 78))
art('tally_red_9', R(10, 50, 180, 100, WHITE, rx=10), C(40, 100, 20, RED), tally(9, 72, 78))
art('tally_cats_7_dogs_5', R(10, 26, 180, 148, WHITE, rx=10), P('M10 100 H190', None, 3, 'opacity=".4"'), thing('cat', 38, 63, .25), tally(7, 74, 44), thing('dog', 38, 137, .25), tally(5, 74, 118))
art('tally_fruit', R(10, 14, 180, 172, WHITE, rx=10), P('M10 71 H190 M10 129 H190', None, 3, 'opacity=".4"'),
    ic('apple', 36, 44, 18), tally(5, 70, 28, 34), ic('banana', 36, 100, 18), tally(3, 70, 84, 34), ic('orange', 36, 158, 18), tally(4, 70, 142, 34))


# ---------------------------------------------------------------- base ten blocks
HUN, TEN, ONE = '#9CC7F5', GREEN, GOLD


def flat(x, y, f):
    x, y, f = r1(x), r1(y), r1(f)
    c = f / 10
    grid = ''.join(f'M{r1(x + c * i)} {y}v{f}M{x} {r1(y + c * i)}h{f}' for i in range(1, 10))
    return R(x, y, f, f, HUN, sw=3.5) + P(grid, None, 1.2, 'opacity=".45"')


def rod(x, y, w, hh, col=TEN):
    x, y, w, hh = r1(x), r1(y), r1(w), r1(hh)
    return R(x, y, w, hh, col, sw=3) + P(''.join(f'M{x} {r1(y + hh * i / 10)}h{w}' for i in range(1, 10)), None, 1.2, 'opacity=".5"')


def units(n, x, y, s, cols=2):
    return ''.join(R(r1(x + (i % cols) * (s + 3)), r1(y + (i // cols) * (s + 3)), s, s, ONE, sw=3) for i in range(n))


def base_ten(hh, tt, oo):
    o = ''
    if hh:
        pts, r = layout(hh, (10, 8, 180, 104 if (tt or oo) else 184), 60, fill=.44)
        f = min(r * 2, 60)
        o += ''.join(flat(x - f / 2, y - f / 2, f) for x, y in pts)
    by = 126 if hh else 40
    bh = 64 if hh else 120
    rw, gap, us = 11, 6, 11
    ucols = 2 if oo > 4 else 1
    uw = ucols * (us + 3) if oo else 0
    tot = tt * (rw + gap) + (18 if tt and oo else 0) + uw
    x = 100 - tot / 2
    for i in range(tt):
        o += rod(x, by, rw, bh)
        x += rw + gap
    if oo:
        x += 18 if tt else 0
        rows = -(-oo // ucols)
        o += units(oo, x, by + bh - rows * (us + 3) + 3, us, ucols)
    return o


for nm in pack(r'base_ten_(\d)_h_(\d)_t_(\d)_o'):
    p = nm.split('_')
    art(nm, base_ten(int(p[2]), int(p[4]), int(p[6])))
art('base_ten_blocks', flat(18, 40, 76), rod(112, 40, 12, 76), units(1, 146, 105, 11), texts([('100', 56, 150), ('10', 118, 150), ('1', 152, 150)], 16, sw=3))


def rods_ones(tt, oo, y=40, hh=120, cross=0, x0=None, rw=14, gap=7):
    us = 14
    ucols = 1 if oo <= 5 else 2
    uw = ucols * (us + 3) if oo else 0
    tot = tt * (rw + gap) - gap + (20 if tt and oo else 0) + uw
    x = (100 - tot / 2) if x0 is None else x0
    o = ''
    for i in range(tt):
        o += rod(x, y, rw, hh)
        if i >= tt - cross:
            o += P(f'M{r1(x - 6)} {r1(y + hh / 2 - 20)}l{rw + 12} 40m0 -40l{-rw - 12} 40', None, 5, f'stroke="{RED}"')
        x += rw + gap
    if oo:
        x += 20 - gap
        rows = -(-oo // ucols)
        o += units(oo, x, y + hh - rows * (us + 3) + 3, us, ucols)
    return o


art('tens_rods_eight', rods_ones(8, 0))
art('tens_rods_nine', rods_ones(9, 0))
art('tens_rods_five_ones_eight', rods_ones(5, 8))
art('tens_rods_nine_ones_three', rods_ones(9, 3, rw=12, gap=5))
art('tens_rods_30_40', rods_ones(3, 0, x0=12), plus(92, 100), rods_ones(4, 0, x0=110))
art('tens_rods_60_minus_20', rods_ones(6, 0, cross=2))
for nm, a, b in (('tens_ones_34_25', 34, 25), ('tens_ones_48_35', 48, 35)):
    art(nm, rods_ones(a // 10, a % 10, y=12, hh=70, rw=12, gap=6), plus(100, 100, 14), rods_ones(b // 10, b % 10, y=118, hh=70, rw=12, gap=6))
art('tens_ones_break_23_14', R(8, 10, 112, 180, G, rx=10), R(128, 10, 64, 180, Y, rx=10),
    rods_ones(2, 0, 20, 70, x0=30, rw=12, gap=6), rods_ones(1, 0, 110, 70, x0=30, rw=12, gap=6), plus(90, 100, 12), units(3, 150, 50, 12, 1) if False else units(3, 152, 40, 12, 1), units(4, 152, 110, 12, 1))


# ---------------------------------------------------------------- sticks in bundles
def bundles(n, box=(8, 12, 184, 176), tag=None):
    cols = min(n, 10)
    rows = -(-n // cols)
    x0, y0, w, hh = box
    cw = w / cols
    bw = min(24, cw * .72)
    bh = min(76, hh / rows - 12)
    body_, lines, bands = '', '', ''
    for i in range(n):
        rr, cc = divmod(i, cols)
        inrow = min(cols, n - rr * cols)
        cx = x0 + w / 2 + (cc - (inrow - 1) / 2) * cw
        cy = y0 + hh / 2 + (rr - (rows - 1) / 2) * (bh + 12)
        x, y = r1(cx - bw / 2), r1(cy - bh / 2)
        body_ += f'M{x} {y}h{r1(bw)}v{r1(bh)}h{r1(-bw)}Z'
        lines += ''.join(f'M{r1(x + bw * k / 4)} {r1(y + 3)}v{r1(bh - 6)}' for k in (1, 2, 3))
        bands += f'M{r1(x - 2)} {r1(cy - 4)}h{r1(bw + 4)}v8h{r1(-bw - 4)}Z'
    return P(body_, TAN, 3.5) + P(lines, None, 1.6, 'opacity=".45"') + P(bands, RED, 3)


for nm in pack(r'sticks_([a-z]+)_tens', lambda m: m[1] in NW):
    art(nm, bundles(num(nm.split('_')[1])))
art('sticks_bundles_12_tens', bundles(12))
art('ten_hundreds_bundles', bundles(10, (8, 20, 184, 160)))
art('stick_long', S(100, 120, 84), stick(20, 100, 180) if False else P('M16 100 L184 100', None, 14), P('M16 100 L184 100', None, 7, f'stroke="{TAN}"'))
art('stick_short', S(100, 120, 40), P('M64 100 L136 100', None, 14), P('M64 100 L136 100', None, 7, f'stroke="{TAN}"'))


# children's drawings: a line for each ten, a dot for each one
def lines_dots(tens, ones, stickw=False):
    o = paper(10, 24, 180, 152)
    tot = tens + ones
    lw, dw = 13, 15
    drows = 2 if ones <= 4 else 3
    width = tens * lw + (16 if tens and ones else 0) + (-(-ones // drows)) * dw
    x = 100 - width / 2 + lw / 2
    d = ''
    for i in range(tens):
        d += f'M{r1(x)} 46V154'
        x += lw
    o += P(d, None, 5, f'stroke="{BLUE}"') if d else ''
    x += (16 if tens and ones else 0) - lw / 2 + dw / 2
    pts = [(x + (i // drows) * dw, 100 + ((i % drows) - (drows - 1) / 2) * 28) for i in range(ones)]
    return o + rings(pts, 5.5, INK, 0)


for nm in pack(r'drawing_(\d+)_lines_(\d+)_dots'):
    p = nm.split('_')
    art(nm, lines_dots(int(p[1]), int(p[3])))
for nm in pack(r'drawing_([a-z]+)_(?:lines|tens)_([a-z]+)_(?:dots|ones)', lambda m: m[1] in NW and m[2] in NW):
    p = nm.split('_')
    art(nm, lines_dots(NW[p[1]], NW[p[3]]))
art('drawing_ten_stick_six_dots', lines_dots(1, 6))
art('tens_sticks_ones_dots', lines_dots(4, 3))


# ---------------------------------------------------------------- bags and boxes of tens and hundreds
def sack(cx, cy, w, hh, col=TAN, lab=None, sz=None):
    x0, x1 = r1(cx - w / 2), r1(cx + w / 2)
    top = r1(cy - hh / 2)
    bot = r1(cy + hh / 2)
    o = P(f'M{r1(cx - w * .22)} {top}Q{r1(x0 - w * .05)} {r1(cy - hh * .15)} {x0} {r1(cy + hh * .2)}Q{x0} {bot} {cx} {bot}Q{x1} {bot} {x1} {r1(cy + hh * .2)}Q{r1(x1 + w * .05)} {r1(cy - hh * .15)} {r1(cx + w * .22)} {top}Z', col, 3.5)
    o += P(f'M{r1(cx - w * .26)} {r1(top + hh * .1)}h{r1(w * .52)}', None, 3.5, f'stroke="{BROWN}"')
    if lab:
        o += text(lab, cx, r1(cy + hh * .2 + (sz or w * .26) / 2), sz or r1(w * .26), sw=max(2, (sz or w * .26) * .16))
    return o


art('bags_5_hundreds_4_tens', *[sack(24 + i * 38, 60, 34, 52, TAN, '100', 10) for i in range(5)],
    *[R(30, 112 + j * 19, 140, 14, WHITE, rx=7, sw=3) + capdots([('#B5573C', [(37 + k * 14, 119 + j * 19) for k in range(10)])], 9, 2.5) for j in range(4)])
art('bags_3_of_10_mielies', *[sack(40 + i * 60, 110, 52, 84, '#C9A26B', '10', 18) + ''.join(ic('mielie', 40 + i * 60 + dx, 62, 9) for dx in (-12, 0, 12)) for i in range(3)])
art('bags_of_ten_nineteen', R(12, 10, 82, 40, WHITE, rx=8), sack(34, 30, 24, 30, TAN), text('= 10', 66, 37, 14, sw=2.6),
    *[sack(r1(20 + (i % 10) * 17.8), 90 + (i // 10) * 46, 15, 34, TAN) for i in range(19)])
art('bags_equal_5_5', *[sack(x, 112, 78, 120, '#D9C7A8') + many('orange', 5, (x - 30, 86, 60, 56), 12) for x in (54, 146)])
art('bags_unequal_1_3', *[sack(x, 112, 78, 120, '#D9C7A8') + many('orange', k, (x - 30, 86, 60, 56), 12) for x, k in ((54, 1), (146, 3))])
art('bags_four_fives', *[sack(52 + (i % 2) * 96, 54 + (i // 2) * 92, 74, 84, '#D9C7A8') + many('orange', 5, (52 + (i % 2) * 96 - 28, 46 + (i // 2) * 92, 56, 40), 10) for i in range(4)])


def box_lab(cx, cy, w, hh, lab, col=WOOD, sz=None):
    x, y = r1(cx - w / 2), r1(cy - hh / 2)
    o = R(x, y, w, hh, col, rx=3, sw=3.5) + P(f'M{x} {r1(y + hh * .25)}h{w}', None, 2.5, 'opacity=".5"')
    return o + text(lab, cx, r1(cy + hh * .12 + (sz or hh * .34) / 2), sz or r1(hh * .34), sw=2.2)


art('boxes_12_of_50', *[box_lab(36 + (i % 4) * 43, 40 + (i // 4) * 58, 38, 46, '50', sz=13) for i in range(12)])
art('boxes_4_hundreds', S(100, 160, 90), *[box_lab(32 + i * 45, 118, 40, 58, '100', sz=12) for i in range(4)])


# ---------------------------------------------------------------- jars, bags and boxes of things
def jitter(pts, r, k=.3):
    out = []
    for i, (x, y) in enumerate(pts):
        v = h(f'{i}{x}{y}')
        out.append((r1(x + ((v % 97) / 97 - .5) * r * k * 2), r1(y + (((v // 97) % 89) / 89 - .5) * r * k * 2)))
    return out


def bottom_fill(n, box, maxr, cols=None):
    pts, r = layout(n, box, maxr, cols)
    if not pts:
        return pts, r
    dy = (box[1] + box[3] - r * 1.05) - max(y for _, y in pts)
    return [(x, r1(y + dy)) for x, y in pts], r


def jar(cx=100, by=180, w=110, hh=130, kind=None, n=0, col=None, maxr=16, dots=False):
    x0 = r1(cx - w / 2)
    top = r1(by - hh)
    o = S(cx, by + 2, w * .6) + R(x0, top + 14, w, hh - 14, GLASS, rx=r1(w * .16), sw=5)
    if n:
        pts, r = bottom_fill(n, (x0 + 8, top + 24, w - 16, hh - 30), maxr)
        if dots:
            o += capdots([(col, jitter(pts, r))], r1(r * 1.9), 2.5)
        else:
            o += ''.join(ic(kind, x, y, r, col) for x, y in pts)
    o += R(r1(cx - w * .4), top, r1(w * .8), 18, RED, rx=4, sw=5)
    return o + P(f'M{r1(x0 + 12)} {top + 34}v{r1(hh * .3)}', None, 5, 'stroke="#FFFFFF" opacity=".8"')


for nm in pack(r'jar_(beans|marbles|sweets)_(\d+|[a-z]+)', lambda m: m[2] in NW or m[2].isdigit()):
    p = nm.split('_')
    k = {'beans': 'bean', 'marbles': 'marble', 'sweets': 'sweet'}[p[1]]
    n = num(p[2])
    art(nm, jar(kind=k, n=n, maxr=13 if n > 10 else 16, dots=n > 20, col={'bean': '#B5573C', 'marble': SKY, 'sweet': ROSE}[k] if n > 20 else None))
art('jar_about_50_sweets', jar(kind='sweet', n=50, col=ROSE, dots=True, maxr=8))
art('jar_sweets_about_fifty', jar(kind='sweet', n=50, col=GOLD, dots=True, maxr=8))
art('jar_marbles_about_100', jar(w=130, hh=150, n=100, col=SKY, dots=True, maxr=6))
art('jar_small', jar(w=60, hh=74))


def netbag(cx, cy, w, hh, kind, n, col=None, maxr=14, dots=False, fill='#FFF3DE'):
    x0, x1 = r1(cx - w / 2), r1(cx + w / 2)
    top, bot = r1(cy - hh / 2), r1(cy + hh / 2)
    shape = f'M{r1(cx - w * .2)} {top}Q{x0} {r1(top + hh * .2)} {x0} {r1(cy + hh * .15)}Q{x0} {bot} {cx} {bot}Q{x1} {bot} {x1} {r1(cy + hh * .15)}Q{x1} {r1(top + hh * .2)} {r1(cx + w * .2)} {top}Z'
    o = P(shape, fill, 0)
    pts, r = bottom_fill(n, (x0 + 10, top + hh * .25, w - 20, hh * .68), maxr)
    if dots:
        o += capdots([(col, pts)], r1(r * 1.9), 2.2)
    else:
        o += ''.join(ic(kind, x, y, r, col) for x, y in pts)
    o += P(shape, None, 5)
    o += P(f'M{r1(cx - w * .2)} {top}l{r1(w * .2)} -12l{r1(w * .2)} 12', None, 5, f'stroke="{RED}"')
    return o


for nm in pack(r'bag_(marbles|oranges)_(\d+)'):
    p = nm.split('_')
    k = p[1][:-1]
    art(nm, S(100, 184, 66), netbag(100, 106, 124, 150, k, int(p[2]), maxr=18 if k == 'orange' else 14))
art('bag_about_300_beans', S(100, 186, 76), sack(100, 112, 150, 150, '#D9C7A8'), capdots([('#B5573C', jitter(layout(60, (40, 96, 120, 74), 6)[0], 6))], 9, 2.4))
art('bag_seeds_about_180', S(100, 186, 76), sack(100, 112, 150, 150, '#C9D9A8'), capdots([(CREAM, jitter(layout(48, (44, 100, 112, 70), 6)[0], 6))], 8, 2.4))


def crayon_box(n, cx=100, by=180, w=164):
    x0 = r1(cx - w / 2)
    fh = 54
    o = S(cx, by + 2, w * .55) + R(x0 + 4, by - fh - 70, w - 8, 80, '#5E7FB8', rx=6, sw=4)
    back = n // 2
    front = n - back
    cols = [RED, BLUE, GOLD, GREEN, PURPLE, ORANGE, ROSE, BROWN, SKY, DGREEN]
    per = max(back, front)
    cw = (w - 20) / per
    cwid = min(5.5, cw * .34)
    for row, k, top in ((0, back, by - fh - 62), (1, front, by - fh - 30)):
        for i in range(k):
            x = r1(x0 + 10 + cw * (i + .5) + (cw * .5 if row == 0 and back < front else 0))
            o += P(f'M{r1(x - cwid)} {by - fh + 6}V{r1(top + 10)}L{x} {r1(top)}L{r1(x + cwid)} {r1(top + 10)}V{by - fh + 6}Z', cols[(i * 3 + row * 5) % 10], 3)
    o += R(x0, by - fh, w, fh, '#7FA3E0', rx=6, sw=5) + P(f'M{x0 + 10} {by - fh + 14}h{w - 20}', None, 3, 'opacity=".4"')
    return o


for nm in pack(r'box_crayons_(\d+)'):
    art(nm, crayon_box(int(nm.split('_')[2])))


# ---------------------------------------------------------------- plates
def plate(cx, cy, w, col=WHITE, kind=None, n=0, maxr=18, icol=None, dots=False):
    hh = w * .62
    o = E(r1(cx), r1(cy), r1(w / 2), r1(hh / 2), col, 5) + E(r1(cx), r1(cy), r1(w * .34), r1(hh * .32), None, 3, f'stroke="{DGREY}" opacity=".6"')
    if n:
        bw, bh = (w * .78, hh * .7) if w > 120 else (w * .92, hh * 1.1)
        box = (cx - bw / 2, cy - bh / 2 - hh * (.06 if w > 120 else .22), bw, bh)
        if dots:
            pts, r = layout(n, box, maxr)
            o += capdots([(icol, jitter(pts, r))], r1(r * 1.9), 2.2)
        else:
            o += many(kind, n, box, maxr, col=icol)
    return o


for nm in pack(r'plate_(apples|cookies|sweets)_(\d+)'):
    p = nm.split('_')
    k = {'apples': 'apple', 'cookies': 'cookie', 'sweets': 'sweet'}[p[1]]
    art(nm, S(100, 160, 80), plate(100, 110, 180, kind=k, n=int(p[2]), maxr=22))
art('plate_cookies_4_same', S(100, 160, 80), plate(100, 110, 180, kind='cookie', n=4, maxr=22))
art('plate_beans_about_200', S(100, 160, 80), plate(100, 110, 184, n=110, icol='#B5573C', dots=True, maxr=5))
art('plate_icon', S(100, 150, 70), plate(100, 104, 170))
for nm, c in (('red', RED), ('white', WHITE), ('yellow', GOLD)):
    art('plate_' + nm, S(100, 150, 70), plate(100, 104, 170, c))
art('plate_round', S(100, 182, 70), C(100, 100, 80, WHITE, 5), C(100, 100, 52, None, 3, f'stroke="{DGREY}" opacity=".6"'))


def food_ring(kinds, cx=100, cy=100, rr=56, r=16):
    o = C(cx, cy, 84, WHITE, 5) + C(cx, cy, 70, None, 3, f'stroke="{DGREY}" opacity=".6"')
    n = len(kinds)
    for i, k in enumerate(kinds):
        a = math.radians(-90 + 360 * i / n)
        o += ic(k, cx + rr * math.cos(a), cy + rr * math.sin(a), r)
    return o


art('plate_pattern_orange_grape', food_ring(['orange', 'grape'] * 4))
art('plate_pattern_same', food_ring(['orange', 'grape'] * 4))
art('plate_pattern_different', food_ring(['orange', 'orange', 'grape'] * 3, r=14))


def plates_row(counts, kind, maxr=16):
    n = len(counts)
    cols = 2 if n <= 4 else 3
    rows = -(-n // cols)
    w = 88 if cols == 2 else 60
    o = ''
    for i, k in enumerate(counts):
        rr, cc = divmod(i, cols)
        inrow = min(cols, n - rr * cols)
        cx = 100 + (cc - (inrow - 1) / 2) * (w + 6)
        y = 112 + (rr - (rows - 1) / 2) * (w * .62 + 40)
        o += plate(cx, y, w, kind=kind, n=k, maxr=maxr)
    return o


art('plates_3_of_4_vetkoek', plates_row([4] * 3, 'vetkoek', maxr=14))
art('plates_five_vetkoek_four', plates_row([4] * 5, 'vetkoek', maxr=12))
art('plates_three_vetkoek_two', plates_row([2] * 3, 'vetkoek', maxr=14))
art('plates_equal_3_3', plates_row([3, 3], 'cookie', maxr=16))
art('plates_fair_3_3', S(100, 150, 90), plates_row([3, 3], 'sweet', maxr=16), badge_tick(100, 40))
art('plates_unequal_2_4', plates_row([2, 4], 'cookie', maxr=16))
art('plates_unfair_4_2', S(100, 150, 90), plates_row([4, 2], 'sweet', maxr=16), badge_cross(100, 40))


def slices(n, cx, cy, s=1):
    o = ''
    for i in range(n):
        x = r1(cx + (i - (n - 1) / 2) * 22 * s)
        o += P(f'M{r1(x - 12 * s)} {r1(cy + 16 * s)}V{r1(cy - 6 * s)}Q{r1(x - 16 * s)} {r1(cy - 18 * s)} {x} {r1(cy - 18 * s)}Q{r1(x + 16 * s)} {r1(cy - 18 * s)} {r1(x + 12 * s)} {r1(cy - 6 * s)}V{r1(cy + 16 * s)}Z', '#F6DDA8', 3.5)
    return o


art('plates_slices_fair', plate(52, 104, 90), slices(2, 52, 98, .85), plate(148, 104, 90), slices(2, 148, 98, .85))
art('plates_slices_unfair', plate(52, 104, 90), slices(3, 52, 98, .75), plate(148, 104, 90), slices(1, 148, 98, .85))
art('plates_spoons_twelve', *[ic('plate', 16 + i * 15.3, 66, 9.5) if False else '' for i in range(0)],
    *[E(r1(22 + (i % 6) * 31.2), r1(38 + (i // 6) * 34), 13, 9, WHITE, 3.5) for i in range(12)],
    *[ic('spoon', r1(22 + (i % 6) * 31.2), r1(126 + (i // 6) * 38), 15) for i in range(12)])
art('plates_washed_six', S(100, 182, 80), R(24, 150, 152, 26, BROWN, rx=6), *[E(r1(46 + i * 22), 112, 11, 46, [WHITE, B, WHITE, Y, WHITE, PK][i], 4) for i in range(6)])


def share(counts, kind='sweet', names=None):
    n = len(counts)
    gap = 196 / n
    o = S(100, 182, 90)
    for i, k in enumerate(counts):
        cx = r1(2 + gap * (i + .5))
        o += peg((names or [kid(j) for j in range(8)])[i], cx, 104, 80)
        o += many(kind, k, (cx - gap * .42, 122, gap * .84, 62), 14)
    return o


art('share_two_two', share([2, 2]))
art('share_three_one', share([3, 1]))
art('fair', share([3, 3]), badge_tick(100, 30))
art('sweets_six_two_friends', share([3, 3], names=['sipho', 'zola']))
art('sweets_12_four_friends', share([3] * 4, names=['neo', 'thandi', 'jabu', 'lebo']))
art('sweets_13_three_friends', share([4] * 3, names=['sipho', 'zola', 'neo']), ic('sweet', 100, 30, 16))


# ---------------------------------------------------------------- eggs
def egg_tray(x, y, w, cols, rows, eggs, col=TRAY):
    cell = w / cols
    hh = cell * rows
    o = R(r1(x), r1(y), r1(w), r1(hh), col, rx=r1(cell * .3), sw=max(2.5, min(4, cell * .2)))
    holes = [(x + cell * (i % cols + .5), y + cell * (i // cols + .5)) for i in range(cols * rows)]
    o += capdots([('#B8915E', holes[eggs:])], r1(cell * .55), 1.5) if eggs < len(holes) else ''
    return o + capdots([(CREAM, holes[:eggs])], r1(cell * .7), max(2, min(3, cell * .2)))


def trays(n, per=10):
    cols = 3 if n > 8 else 2
    rows = -(-n // cols)
    tw = 56
    th = tw * .4
    gy = min(th + 12, 184 / rows)
    o, body_, holes = '', '', []
    for i in range(n):
        rr, cc = divmod(i, cols)
        inrow = min(cols, n - rr * cols)
        x = r1(100 + (cc - (inrow - 1) / 2) * (tw + 6) - tw / 2)
        y = r1(100 + (rr - (rows - 1) / 2) * gy - th / 2)
        body_ += f'M{x} {y}h{tw}v{r1(th)}h{-tw}Z'
        cell = tw / 5
        holes += [(x + cell * (k % 5 + .5), y + cell * (k // 5 + .5)) for k in range(10)]
    return P(body_, TRAY, 3) + capdots([(CREAM, holes)], 8, 2.2)


art('egg_trays_18', trays(18))
art('egg_trays_fourteen', trays(14))
art('egg_trays_seventeen', trays(17))
art('egg_trays_twenty_seventeen', S(100, 160, 90), egg_tray(16, 40, 168, 5, 4, 17))
art('egg_box_twelve_nine_eggs', S(100, 150, 90), egg_tray(16, 64, 168, 6, 2, 9, '#C9D9E8'))
art('eggs_26_boxes_of_6', *[egg_tray(14 + (i % 2) * 92, 18 + (i // 2) * 72, 80, 3, 2, 6, '#C9D9E8') for i in range(4)],
    E(80, 172, 9, 12, CREAM, 3.5), E(120, 172, 9, 12, CREAM, 3.5))
art('eggs_five_five', S(100, 176, 90), *[E(r1(24 + i * 38), 76, 16, 21, CREAM, 4) for i in range(5)], *[E(r1(24 + i * 38), 144, 9, 12, CREAM, 3.5) for i in range(5)])


def nest_at(cx, cy, s=1):
    return thing('nest', cx, cy, s)


art('egg_inside_nest', S(100, 160, 80), E(100, 84, 18, 24, CREAM, 4), nest_at(100, 118, .8))
art('eggs_in_nest', S(100, 160, 80), E(74, 88, 16, 21, CREAM, 4), E(100, 82, 16, 21, CREAM, 4), E(126, 88, 16, 21, CREAM, 4), nest_at(100, 118, .8))
art('egg_next_to_nest', S(100, 160, 90), nest_at(76, 104, .62), E(166, 128, 16, 21, CREAM, 4))
art('eggs_under_nest', S(100, 172, 80), P('M10 60 Q100 50 190 64', None, 10, f'stroke="{BROWN}"'), nest_at(100, 70, .55), E(78, 150, 14, 18, CREAM, 4), E(100, 154, 14, 18, CREAM, 4), E(122, 150, 14, 18, CREAM, 4))
art('egg_on_leaf', S(100, 160, 80), g(0, 30, 1, P('M24 120 Q60 70 176 100 Q120 150 24 120 Z', GREEN), P('M30 118 Q100 104 170 100', None, 3)), E(100, 98, 20, 26, CREAM, 4))
art('egg_under_leaf', S(100, 170, 80), E(100, 140, 20, 26, CREAM, 4), P('M18 96 Q60 40 182 76 Q120 132 18 96 Z', GREEN), P('M26 94 Q100 76 176 76', None, 3))


# ---------------------------------------------------------------- hands
def hand(cx, by, s=1, up=5, col=SKIN1, flip=False):
    """A hand seen from the front, fingers up; up = how many are raised."""
    k = -1 if flip else 1
    X = lambda v: r1(cx + v * s * k)
    Y = lambda v: r1(by - v * s)
    o = ''
    fx = (-15, -5, 5, 15)
    lens = (30, 36, 34, 26)
    raised = [i < up for i in range(4)] if up < 5 else [True] * 4
    for i, (x, L) in enumerate(zip(fx, lens)):
        top = 50 + (L if raised[i] else 4)
        d = f'M{X(x)} {Y(44)}L{X(x)} {Y(top)}'
        o += P(d, None, r1(13 * s)) + P(d, None, r1(7 * s), f'stroke="{col}"')
    th = f'M{X(16)} {Y(18)}L{X(36 if up >= 5 else 22)} {Y(40 if up >= 5 else 30)}'
    o += P(th, None, r1(14 * s)) + P(th, None, r1(8 * s), f'stroke="{col}"')
    o += R(X(-22) if k == 1 else X(22), Y(54), r1(44 * s), r1(54 * s), col, rx=r1(14 * s), sw=r1(min(5, max(2.5, 5 * s))))
    return o


art('hand_five_fingers', S(100, 186, 50), hand(100, 184, 1.9))
art('hands_ten_fingers', S(100, 176, 80), hand(56, 174, 1.4, flip=True), hand(144, 174, 1.4))
art('hands_8', *[hand(r1(30 + (i % 4) * 46), 92 + (i // 4) * 86, .74) for i in range(8)])
art('hands_one_more', S(100, 176, 84), hand(50, 170, 1.2, up=3, flip=True), plus(100, 110), hand(152, 170, 1.2, up=1))
art('hands_clap', S(100, 184, 50), g(84, 120, 1, hand(0, 60, 1.3, flip=True), rot=14), g(116, 120, 1, hand(0, 60, 1.3), rot=-14),
    P('M40 40 l-16 -14 M34 74 l-22 -2 M160 40 l16 -14 M166 74 l22 -2', None, 5, f'stroke="{GOLD}"'))


def palm(cx, cy, n, col=SKIN1):
    o = ''
    for i, (x, L) in enumerate(zip((-36, -12, 12, 36), (40, 50, 48, 34))):
        d = f'M{cx + x} {cy - 30}L{cx + x * 1.15:.1f} {cy - 30 - L}'
        o += P(d, None, 22) + P(d, None, 14, f'stroke="{col}"')
    o += P(f'M{cx + 52} {cy + 6}L{cx + 80} {cy - 26}', None, 22) + P(f'M{cx + 52} {cy + 6}L{cx + 80} {cy - 26}', None, 14, f'stroke="{col}"')
    o += E(cx, cy + 10, 62, 50, col, 5)
    return o + many('counter', n, (cx - 46, cy - 18, 92, 64), 15)


for nm in pack(r'hand_counters_(\d+)'):
    art(nm, palm(96, 112, int(nm.split('_')[2])))


# ---------------------------------------------------------------- clocks and time
def clk(cx, cy, r, h, m, nums=False, red=None, col=WHITE):
    return clockface(cx, cy, r, col, nums=nums) + hands_at(cx, cy, r, h, m, red=red)


for sl in pack(r'clock_(\d+)_(\d\d)'):
    hh_, mm_ = sl.split('_')[1:]
    art(sl, clock_pic(int(hh_), int(mm_)))
art('clock_face', clock_pic(10, 10))
art('clock_hands', clock_pic(4, 0, red='short'))
art('clock_quarter_past_quarter_to', clk(53, 100, 37, 6, 15, True, 'long'), clk(147, 100, 37, 6, 45, True, 'long'))


def count_fives():
    o = S(100, 192, 56) + clockface(100, 100, 82, nums=False) + C(100, 100, 6, INK, 0)
    its = []
    for i in range(1, 13):
        a = math.radians(i * 30 - 90)
        its.append((str(i * 5), r1(100 + 56 * math.cos(a)), r1(105 + 56 * math.sin(a))))
    return o + texts(its, 12, col=BLUE, sw=2.4)


art('clock_count_fives', count_fives())


def span(times, step):
    """A start clock and an end clock, and a time line under them with one
    hop for every hour or half hour (step in minutes) between them."""
    t0, t1 = times
    a, b = t0[0] * 60 + t0[1], t1[0] * 60 + t1[1]
    if b <= a:
        b += 720
    o = clk(52, 58, 38, *t0) + clk(148, 58, 38, *t1)
    lo, hi = a // 60, -(-b // 60)
    x1, x2, y = 18, 182, 170
    px = lambda t: r1(x1 + (x2 - x1) * (t - lo * 60) / ((hi - lo) * 60))
    o += P(f'M{x1} {y}H{x2}' + ''.join(f'M{px(t):g} {y - (7 if t % 60 else 11)}v{7 if t % 60 else 11}' for t in range(lo * 60, hi * 60 + 1, 30)), None, 4)
    o += texts([(str((t // 60 - 1) % 12 + 1), px(t), y + 22) for t in range(lo * 60, hi * 60 + 1, 60)], 12, sw=2.4)
    t, hops = a, ''
    while t < b:
        nt = min(b, t + (step if isinstance(step, int) else (60 if b - t >= 60 else 30)))
        xa, xb = px(t), px(nt)
        hh = r1(min(34, (xb - xa) * .75))
        hops += f'M{xa:g} {y - 4}Q{r1((xa + xb) / 2):g} {r1(y - 4 - hh * 2):g} {xb:g} {y - 4}'
        t = nt
    o += P(hops, None, 4, f'stroke="{RED}"')
    o += capdots([(RED, [(px(a), y)]), (BLUE, [(px(b), y)])], 12)
    return o


art('clock_2_to_4', span([(2, 0), (4, 0)], 60))
art('clock_8_to_1', span([(8, 0), (1, 0)], 60))
art('clock_2_to_half_past_4', span([(2, 0), (4, 30)], 'mix'))
art('clocks_8_and_10', span([(8, 0), (10, 0)], 60))
art('clocks_8_and_9_30', span([(8, 0), (9, 30)], 'mix'))
art('clock_1_to_3_half_hours', span([(1, 0), (3, 0)], 30))
art('clock_9_to_11_half_hours', span([(9, 0), (11, 0)], 30))
art('clock_half_hours_4_to_6', span([(4, 0), (6, 0)], 30))
art('clock_hours_12_to_3', span([(12, 0), (3, 0)], 60))
art('clock_hours_9_to_12', span([(9, 0), (12, 0)], 60))


def how_long(lab, part=1.0):
    """A card for a length of time: a clock with the time gone by shaded."""
    o = S(100, 184, 70) + R(10, 46, 180, 108, WHITE, rx=16)
    cx, cy, r = 52, 100, 30
    o += C(cx, cy, r + 6, B) + C(cx, cy, r, WHITE, 4)
    if part >= 1:
        o += C(cx, cy, r - 3, Y, 0)
    else:
        a = math.radians(360 * part - 90)
        o += P(f'M{cx} {cy}V{cy - r + 3}A{r - 3} {r - 3} 0 {1 if part > .5 else 0} 1 {r1(cx + (r - 3) * math.cos(a)):g} {r1(cy + (r - 3) * math.sin(a)):g}Z', Y, 0)
    sz = min(30, 80 / width(lab, 10) * 10)
    return o + hands_at(cx, cy, r, 12, 0, only='long') + text(lab, 136, r1(100 + sz / 2), r1(sz))


for w_, lab_, part_ in (('half_hour', '1/2 h', .5), ('one_hour', '1 h', 1), ('two_hours', '2 h', 1), ('three_hours', '3 h', 1),
                        ('ten_hours', '10 h', 1), ('seventeen_hours', '17 h', 1)):
    art('time_' + w_, how_long(lab_, part_))


# ---------------------------------------------------------------- graphs and charts
def bargraph(vals, icons, cols=None, maxv=None, isz=.2, step=1, grid=True):
    """Bars made of stacked blocks (one block for each one), a numbered
    side, and a picture under each bar."""
    maxv = maxv or max(vals)
    n = len(vals)
    x0, x1, top, base = 38, 190, 12, 146
    uh = (base - top) / maxv
    w = (x1 - x0) / n
    cols = cols or [RED, BLUE, GOLD, GREEN, PURPLE, ORANGE]
    o = P(f'M{x0} {r1(base - uh):g}' + f'H{x1}m{x0 - x1} {r1(-uh):g}' * (maxv - 1) + f'H{x1}', None, 2, 'opacity=".15"') if grid else P(f'M{x0 - 6} {r1(base - uh):g}' + f'h6m-6 {r1(-uh):g}' * (maxv - 1) + 'h6', None, 3)
    for i, v in enumerate(vals):
        bw = min(46, w * .62)
        x = r1(x0 + i * w + (w - bw) / 2)
        o += R(x, r1(base - v * uh), r1(bw), r1(v * uh), cols[i % len(cols)], rx=2, sw=4)
        if v > 1:
            o += P(f'M{x:g} {r1(base - uh):g}' + f'h{r1(bw):g}m{r1(-bw):g} {r1(-uh):g}' * (v - 2) + f'h{r1(bw):g}', None, 2.5)
        ik = icons[i]
        cx = r1(x + bw / 2)
        o += ik(cx, base + 28) if callable(ik) else ic(ik[1:], cx, base + 28, 17) if ik[0] == '*' else thing(ik, cx, base + 28, isz)
    o += P(f'M{x0} {top - 6}V{base}H{x1 + 4}', None, 5)
    o += texts([(str(j), x0 - 13, r1(base - j * uh + 5)) for j in range(step, maxv + 1, step)], 10 if maxv > 6 else 12, sw=2.2)
    return o


for kind_, nums_, ic_, col_ in (('dogs', (4, 6, 8), 'dog', BROWN), ('mango', (2, 3, 5), 'mango', ORANGE)):
    for v_ in nums_:
        art(f'bar_{kind_}_{v_}', bargraph([v_], [ic_], [col_], 8 if kind_ == 'dogs' else 6, .24))


def sausage(x, y, s=1):
    return g(x, y, s, P('M-26 4C-30 -22 6 -28 20 -10C30 4 18 22 0 20C-14 18 -16 4 -4 0C6 -3 10 8 2 10', None, 15),
             P('M-26 4C-30 -22 6 -28 20 -10C30 4 18 22 0 20C-14 18 -16 4 -4 0C6 -3 10 8 2 10', None, 9, 'stroke="#A8503A"'))


art('chart_braai_food', bargraph([8, 6, 4, 7], [lambda x, y: sausage(x, y, .62), 'chicken', 'mielie', 'pap'], [ROSE, GOLD, GREEN, CREAM], 8))
art('graph_claps_stamps', bargraph([4, 2], ['child_clapping', 'feet'], [GOLD, BLUE], 5, .24))
art('graph_favourite_sport', bargraph([8, 5, 4, 6], ['soccer_ball', 'rugby_ball', 'cricket_bat', lambda x, y: ic('ball', x, y, 19, GOLD)], [GREEN, RED, BLUE, PURPLE], 8))
art('graph_school_transport', bargraph([9, 6, 4, 3], [lambda x, y: peg('sipho', x, y + 20, 42), 'taxi', 'bus', 'car'], [GREEN, GOLD, ORANGE, RED], 9))


def sticker_chart(n, kind, col=None, head=None, title=None):
    """A chart page with one sticker for each one, in a column of pairs."""
    o = S(100, 192, 60) + R(46, 10, 108, 178, WHITE, rx=10)
    if title:
        o += R(46, 10, 108, 34, RED, rx=10) + R(46, 36, 108, 8, RED, sw=0) + P('M46 44h108', None, 4) + text(title, 100, 33, 15, col=WHITE, sw=3)
    top = 56 if title else 20
    o += many(kind, n, (54, top, 92, 176 - top), 20, cols=2, col=col)
    return o


for w_ in ('three', 'four', 'five'):
    art(f'chart_{w_}_balls', sticker_chart(NW[w_], 'ball', ORANGE))
for mo_, w_ in (('july', 'six'), ('june', 'two'), ('may', 'four')):
    art(f'chart_{mo_}_{w_}', sticker_chart(NW[w_], 'cake', None, None, mo_.title()))


def picto(rows, sizes=None):
    """A pictograph: rows of pictures on a board, one picture for each one,
    lined up in columns so the rows can be compared."""
    n = len(rows)
    maxc = max(v for _, v, _ in rows)
    hh = min(52, 168 / n)
    step = min(hh * .95, 168 / maxc)
    r = r1(step * .4)
    y0 = 100 - hh * n / 2
    o = R(8, r1(y0 - 8), 184, r1(hh * n + 16), WHITE, rx=12)
    o += P(''.join(f'M14 {r1(y0 + i * hh):g}H186' for i in range(1, n)), None, 2.5, 'opacity=".3"')
    for i, (kind, v, col) in enumerate(rows):
        y = y0 + hh * (i + .5)
        o += ''.join(ic(kind, 18 + step * (j + .5), y, r, col) for j in range(v))
    return o


art('pictograph_cups_plates', picto([('cup', 3, BLUE), ('plate', 2, None)]))
art('pictograph_spoons_forks', picto([('spoon', 4, None), ('fork', 1, None)]))
art('pictograph_clothes', picto([('jersey', 5, RED), ('coat', 3, GOLD), ('hat', 2, BLUE)]))
art('pictograph_fish_3', picto([('fish', 3, None), ('bird', 5, None)]))
art('pictograph_bananas_6', picto([('banana', 6, None), ('apple', 4, None), ('orange', 5, None)]))


def picto_people(rows):
    """Each face stands for one learner; a picture starts each row."""
    n = len(rows)
    hh = 168 / n
    maxc = max(v for _, v in rows)
    step = min(hh * .9, 124 / maxc)
    r = r1(step * .4)
    o = R(8, 8, 184, 184, WHITE, rx=12) + P('M58 14V186', None, 3, 'opacity=".4"')
    faces = []
    for i, (icon, v) in enumerate(rows):
        y = r1(16 + hh * (i + .5))
        o += thing(icon, 33, y, hh / 200 * .85)
        faces += [(r1(70 + step * j), y) for j in range(v)]
    o += rings(faces, r, Y, 3)
    o += P(''.join(f'M{r1(x - r * .45):g} {r1(y + r * .1):g}q{r1(r * .45):g} {r1(r * .5):g} {r1(r * .9):g} 0' for x, y in faces), None, 2.5)
    return o


art('pictograph_travel', picto_people([('walking', 5), ('taxi', 7), ('bus', 4), ('car', 2)]))

def chart_row(kind, n, col=None):
    """One row of a sticker chart, lined up from the left so rows compare."""
    return R(8, 64, 184, 72, WHITE, rx=12) + ''.join(ic(kind, 34 + i * 26.4, 100, 12, col) for i in range(n))


for n_ in (4, 5, 6):
    art(f'row_{n_}_apples', chart_row('apple', n_))
for kind_, n_, col_ in (('circles', 6, GOLD), ('squares', 4, BLUE), ('triangles', 5, GREEN)):
    art(f'row_{kind_}', chart_row(kind_[:-1], n_, col_))


# ---------------------------------------------------------------- compact numbers
from font import glyph_run, measure
import re as _re

_ARGS = {'M': 2, 'L': 2, 'Q': 4, 'A': 7}


def _f(v):
    t = f'{round(v, 1):g}'
    return t.replace('0.', '.') if t.startswith(('0.', '-0.')) else t


def numrun(items, size, col=INK, sw=2):
    """Many short numbers [(s, x, baseline_y)] in the shared font, drawn as
    one path with relative moves so a page of dates stays small."""
    k = size / 14
    tr = sw / k * .45
    d, px, py = '', None, None
    for st, x, y in items:
        w = measure(st, tr) * k
        gd, _ = glyph_run(st, tr)
        ox, oy = (x - w / 2) / k, y / k
        toks = _re.findall(r'[A-Za-z]|-?[\d.]+', gd)
        i = 0
        while i < len(toks):
            c = toks[i]
            n = _ARGS[c]
            a = [float(t) for t in toks[i + 1:i + 1 + n]]
            i += 1 + n
            if c == 'A':
                ex, ey = a[5] + ox, a[6] + oy
                d += f'a{_f(a[0])} {_f(a[1])} 0 {int(a[3])} {int(a[4])} {_f(ex - px)} {_f(ey - py)}'
                px, py = ex, ey
                continue
            pts = [(a[j] + ox, a[j + 1] + oy) for j in range(0, n, 2)]
            if c == 'M' and px is None:
                d += f'M{_f(pts[0][0])} {_f(pts[0][1])}'
            else:
                d += c.lower() + ' '.join(f'{_f(qx - px)} {_f(qy - py)}' for qx, qy in pts)
            px, py = pts[-1]
    d = _re.sub(r' -', '-', d)
    return f'<g transform="scale({k:.3f})" stroke="{col}" stroke-width="{_f(sw / k)}"><path d="{d}"/></g>'


# ---------------------------------------------------------------- calendars and dates
def cal(first=0, days=31, title=None, marks=None, cakes=(), shade_col=None, col=RED):
    """A month page: an optional title bar, a row of day names (Monday
    first), then the dates. marks {day: colour} ring a date; a day in cakes
    shows a birthday cake; shade_col shades one whole weekday column."""
    marks = marks or {}
    x, y, w, hh = 10, 10, 180, 180
    o = R(x, y, w, hh, WHITE, rx=8)
    top = y
    if title:
        o += R(x, y, w, 32, col, rx=8) + R(x, y + 24, w, 8, col, sw=0) + P(f'M{x} {y + 32}h{w}', None, 5) + text(title, 100, y + 24, 16, col=WHITE, sw=3.4)
        top = y + 32
    cw = (w - 8) / 7
    nrows = -(-(first + days) // 7)
    rh = (y + hh - top - 26) / nrows
    if shade_col is not None:
        o += R(r1(x + 4 + cw * shade_col), top + 4, r1(cw), r1(hh - (top - y) - 8), '#FFE08A', rx=4, sw=0)
    o += texts([(d, r1(x + 7 + (w - 14) / 7 * (i + .5)), top + 19) for i, d in enumerate(words('g_maths:calendar_week_party_friday.days', 7))], 8.5, col=col, sw=2.2)
    o += P(f'M{x} {top + 26}h{w}', None, 3, 'opacity=".4"')
    nums, ck = [], []
    for d in range(1, days + 1):
        rr, cc = divmod(first + d - 1, 7)
        cx, cy = r1(x + 4 + cw * (cc + .5)), r1(top + 26 + rh * (rr + .5))
        if d in cakes:
            ck.append((cx, cy))
            continue
        if d in marks:
            o += C(cx, cy, r1(min(cw, rh) * .52), marks[d], 3)
        nums.append((str(d), cx, r1(cy + 4)))
    if ck:
        o += P(''.join(f'M{r1(x_ - 8):g} {r1(y_ + 9):g}v-10q0-3 3-3h10q3 0 3 3v10z' for x_, y_ in ck), PK, 3)
        o += P(''.join(f'M{x_:g} {r1(y_ - 4):g}v-5' for x_, y_ in ck), None, 3) + capdots([(GOLD, [(x_, r1(y_ - 11)) for x_, y_ in ck])], 5, 2)
    return o + numrun(nums, 9)


art('calendar_15th_is_friday', cal(4, 31, marks={15: Y}))
art('calendar_month_starts_wednesday', cal(2, 30, marks={1: Y}))
art('calendar_saturdays_4', cal(0, 30, marks={d: Y for d in (6, 13, 20, 27)}))
art('calendar_3_birthdays', cal(3, 30, cakes=(4, 17, 25)))
art('calendar_birthdays', cal(1, 31, cakes=(9, 22), col=BLUE))
for sl_, first_, kw_ in (('calendar_march', 0, dict(marks={21: Y})), ('calendar_august_six_birthdays', 6, dict(cakes=(2, 7, 11, 18, 24, 29), col=GREEN)),
                         ('calendar_may_four_birthdays', 5, dict(cakes=(5, 13, 20, 28), col=PURPLE)), ('calendar_october_three_cakes', 4, dict(cakes=(3, 15, 26), col=ORANGE))):
    art(sl_, cal(first_, 31, sl_.split('_')[1].title(), **kw_))
alias('calendar_twelve_months', 'calendar_year')


def day_page(cx, cy, d, col, faded=False, ring=False):
    o = R(cx - 25, cy - 34, 50, 70, '#ECECEC' if faded else WHITE, rx=6) + R(cx - 25, cy - 34, 50, 16, col, rx=6) + R(cx - 25, cy - 26, 50, 8, col, sw=0) + P(f'M{cx - 25} {cy - 18}h50', None, 4)
    o += text(str(d), cx, cy + 22, 24, col=DGREY if faded else INK)
    if ring:
        o += R(cx - 31, cy - 40, 62, 82, None, rx=10, sw=5, extra=f'stroke="{RED}"')
    return o


art('calendar_three_days', S(100, 176, 90), day_page(32, 96, 8, GREY, True), day_page(100, 96, 9, RED, ring=True), day_page(168, 96, 10, BLUE),
    arrow(54, 152, 82, 152, DGREY, 4), arrow(118, 152, 146, 152, DGREY, 4))


def date_card(d, month, col=RED):
    o = S(100, 186, 66) + R(36, 22, 128, 150, WHITE, rx=12) + R(36, 22, 128, 42, col, rx=12) + R(36, 57, 128, 7, col, sw=0) + P('M36 64h128', None, 5)
    o += P('M66 14v18M134 14v18', None, 8)
    sz = min(18, 112 / width(month, 10) * 10)
    return o + text(month, 100, r1(41 + sz / 2), r1(sz), col=WHITE, sw=3.2) + text(str(d), 100, 146, 60)


for sl in pack(r'date_(\d+)_([a-z]+)'):
    d_, mo_ = sl.split('_')[1:]
    art(sl, date_card(int(d_), mo_.title(), {'march': GREEN, 'may': PURPLE, 'october': ORANGE, 'november': BLUE}.get(mo_, RED)))


# ---------------------------------------------------------------- rows and patterns
def shelf_row(items, r=15):
    """A row of things on a white strip: items are (kind, colour, scale)."""
    n = len(items)
    step = min(44, 176 / n)
    x0 = 100 - step * (n - 1) / 2
    o = R(6, 70, 188, 60, WHITE, rx=12)
    for i, (kind, col, sc) in enumerate(items):
        o += ic(kind, x0 + i * step, 100, r * sc, col)
    return o


art('row_big_small_repeat', shelf_row([('circle', BLUE, 1 if i % 2 == 0 else .55) for i in range(6)]))
art('row_random_colours', shelf_row([('counter', c, 1) for c in (RED, BLUE, BLUE, GOLD, RED, GREEN)]))
art('row_red_blue_repeat', shelf_row([('counter', RED if i % 2 == 0 else BLUE, 1) for i in range(6)]))
art('row_star_moon_repeat', shelf_row([('star', GOLD, 1) if i % 2 == 0 else ('moon', MOONY, 1) for i in range(6)], 18))
art('row_cup_cup', shelf_row([('cup', BLUE, 1)] * 4, 19))
art('row_cup_spoon', shelf_row([('cup', BLUE, 1) if i % 2 == 0 else ('spoon', GREY, 1) for i in range(4)], 19))
art('row_spoon_fork_fork', shelf_row([('spoon', GREY, 1) if i % 3 == 0 else ('fork', None, 1) for i in range(6)], 17))
art('row_spoon_fork_spoon', shelf_row([('fork', None, 1) if i % 3 == 1 else ('spoon', GREY, 1) for i in range(6)], 17))


def crayon_drawing(items, sw=5):
    """Shapes drawn with crayon on paper: items are (kind, x, y, r, colour)."""
    o = paper()
    for kind, x, y, r, col in items:
        o += ic(kind, x, y, r, col)
    return o


def draw_row(kinds, y, cols, r=12, x0=40, step=30):
    return [(k, x0 + i * step, y, r, cols[i % len(cols)]) for i, k in enumerate(kinds)]


art('drawing_pattern_repeat', crayon_drawing(draw_row(['circle', 'triangle'] * 2 + ['circle'], 72, [RED, BLUE]) + draw_row(['triangle', 'circle'] * 2 + ['triangle'], 128, [BLUE, RED])))
art('drawing_shapes_mixed', crayon_drawing(draw_row(['circle', 'square', 'square', 'triangle', 'circle'], 72, [RED, GOLD, BLUE, GREEN, PURPLE]) + draw_row(['triangle', 'triangle', 'circle', 'square', 'triangle'], 128, [GOLD, RED, GREEN, PURPLE, BLUE])))
art('drawing_star_heart_repeat', crayon_drawing(draw_row(['star', 'heart'] * 2 + ['star'], 72, [GOLD, ROSE]) + draw_row(['heart', 'star'] * 2 + ['heart'], 128, [ROSE, GOLD])))
art('drawing_scribble', paper(), P('M36 120C40 60 90 40 100 80S60 150 110 140 170 60 140 50 60 90 80 150 150 160', None, 5, f'stroke="{BLUE}"'),
    P('M50 60c20-20 40 10 30 30s-30 10-20-10', None, 5, f'stroke="{RED}"'))
art('drawing_zigzag_repeat', paper(), P('M30 70' + 'l14 -20l14 20' * 5, None, 6, f'stroke="{RED}"'), P('M30 140' + 'l14 -20l14 20' * 5, None, 6, f'stroke="{BLUE}"'),
    P('M30 105' + 'h28' * 5, None, 6, f'stroke="{GREEN}" stroke-dasharray="14 10"'))
art('drawing_circles_four', paper(), many('circle', 4, (30, 40, 140, 120), 26, cols=2, col=WHITE))
art('drawing_circles_three', paper(), many('circle', 3, (30, 40, 140, 120), 26, cols=2, col=WHITE))


def shells_mixed():
    pts = [(48, 58, 1), (122, 62, .55), (156, 92, 1), (70, 108, .55), (118, 128, 1), (46, 150, .55), (150, 156, .55)]
    return paper() + ''.join(ic('shell', x, y, 22 * s, PK) for x, y, s in pts)


def shells_sorted():
    o = paper() + sep(100, 26, 174)
    o += ''.join(ic('shell', 56, y, 22, PK) for y in (54, 100, 146))
    o += ''.join(ic('shell', x, y, 12, PK) for x, y in ((130, 60), (160, 60), (130, 100), (160, 100), (145, 140)))
    return o


art('drawing_shells_mixed', shells_mixed())
art('drawing_shells_sorted', shells_sorted())


def two_hoops(a, ka, b, kb, ca=None, cb=None, on_paper=True):
    o = paper() if on_paper else ''
    o += hoop(18, 40, 80, 120, GREEN) + hoop(102, 40, 80, 120, BLUE)
    o += many(ka, a, (30, 56, 56, 88), 14, cols=2, col=ca) + many(kb, b, (114, 56, 56, 88), 14, cols=2, col=cb)
    return o


art('drawing_six_leaves_four_stones', two_hoops(6, 'leaf', 4, 'stone', GREEN, DGREY))
art('drawing_four_leaves_six_stones', two_hoops(4, 'leaf', 6, 'stone', GREEN, DGREY))


def toy(x, y, r, col):
    return R(r1(x - r), r1(y - r), r1(2 * r), r1(2 * r), col, rx=4, sw=4) + R(r1(x - r * .45), r1(y - r * .45), r1(r * .9), r1(r * .9), WHITE, rx=2, sw=3)


def one_hoop(n, kind, col=None, maxr=26):
    o = S(100, 178, 76) + hoop(14, 24, 172, 152, PURPLE, 5)
    if kind == 'toy':
        pts, r = layout(n, (40, 52, 120, 96), maxr)
        return o + ''.join(toy(x, y, r * .85, col) for x, y in pts)
    return o + many(kind, n, (40, 52, 120, 96), maxr, col=col)


art('group_blue_three', one_hoop(3, 'toy', BLUE))
art('group_red_four', one_hoop(4, 'toy', RED))
art('group_circles_six', one_hoop(6, 'circle', GOLD))
art('group_squares_four', one_hoop(4, 'square', BLUE))
art('group_squares_three', one_hoop(3, 'square', BLUE))
art('group_triangles_five', one_hoop(5, 'triangle', GREEN))
art('group_leaves_six', one_hoop(6, 'leaf', GREEN))
art('group_stones_four', one_hoop(4, 'stone', DGREY))


def sticks_path(segs, col=TAN):
    d = ''.join(f'M{r1(a):g} {r1(b):g}L{r1(c):g} {r1(e):g}' for a, b, c, e in segs)
    return P(d, None, 12) + P(d, None, 6, f'stroke="{col}"')


def stick_tri(cx, by, s):
    """A triangle of three sticks with small gaps at the corners."""
    top, l, r = (cx, by - s * .87), (cx - s / 2, by), (cx + s / 2, by)
    def cut(p, q, k=.1):
        return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k, q[0] + (p[0] - q[0]) * k, q[1] + (p[1] - q[1]) * k)
    return [cut(l, r), cut(l, top), cut(r, top)]


art('stick_triangles_step_3', S(100, 150, 84), sticks_path(stick_tri(40, 130, 50) + stick_tri(100, 130, 50) + stick_tri(160, 130, 50)))
art('stick_bottle_top_pattern', R(6, 66, 188, 68, WHITE, rx=12), sticks_path([(20 + i * 46, 80, 20 + i * 46, 120) for i in range(4)]),
    ''.join(ic('bottletop', 43 + i * 46, 100, 14, RED) for i in range(4)))


# ---------------------------------------------------------------- sharing, halves and groups
for sl in pack(r'groups_(\d)_of_(\d)'):
    a_, b_ = sl.split('_')[1::2]
    art(sl, groups(int(a_), int(b_)))
art('groups_unequal_5_4_3', group_grid([5, 4, 3], 'counter', (6, 40, 188, 120), cols=3, maxr=16))
art('sweet_groups_two_three_five', group_grid([2, 3, 5], 'sweet', (6, 40, 188, 120), cols=3, maxr=16))
art('marbles_groups_of_two', group_grid([2, 2, 2], 'marble', (6, 50, 188, 100), cols=3, maxr=18))
art('marbles_six_fives', group_grid([5] * 6, 'marble', cols=3, maxr=12))
art('sweets_eight_fives', group_grid([5] * 8, 'sweet', cols=4, maxr=12))
art('sweets_20_in_fifths', group_grid([4] * 5, 'sweet', cols=3, maxr=13))
art('oranges_16_quarters', group_grid([4] * 4, 'orange', cols=2, maxr=18))
art('oranges_10_two_halves', group_grid([5, 5], 'orange', (6, 30, 188, 140), cols=2, maxr=18), sep(100, 40, 160))
art('sweets_8_two_groups', group_grid([4, 4], 'sweet', (6, 30, 188, 140), cols=2, maxr=18), sep(100, 40, 160))
art('apples_10_in_2', group_grid([5, 5], 'apple', (6, 30, 188, 140), cols=2, maxr=18))
art('apples_12_in_3', group_grid([4, 4, 4], 'apple', (6, 40, 188, 120), cols=3, maxr=16, icols=2))
art('sweets_6_in_2', group_grid([3, 3], 'sweet', (6, 40, 188, 120), cols=2, maxr=18))
art('sweets_6_in_3', group_grid([2, 2, 2], 'sweet', (6, 40, 188, 120), cols=3, maxr=18))
art('apples_8_circled_2', circled(8, 2, 'apple', rows=2, maxr=18))
art('apples_8_circled_4', circled(8, 4, 'apple', rows=2, maxr=18))
art('sweets_10_circled_3', circled(10, 3, 'sweet', rows=2, maxr=11))
art('sweets_10_circled_5', circled(10, 5, 'sweet', rows=2, maxr=11))
art('oranges_21_bags_of_5', *[netbag(36 + (i % 2) * 64, 52 + (i // 2) * 84, 58, 72, 'orange', 5, maxr=12) for i in range(4)], ic('orange', 166, 96, 16))
art('mielies_seven_and_one', two_groups(7, 1, 'mielie', GOLD, GOLD, maxr=20))
art('mielies_six_and_two', two_groups(6, 2, 'mielie', GOLD, GOLD, maxr=20))


def pot_of(cx, by, n):
    o = ''.join(ic('mielie', cx - 15 + i * 15, by - 68, 15) for i in range(n))
    return o + P(f'M{cx - 25} {by - 44}h50l-5 40q-2 4-6 4h-28q-4 0-6-4Z', '#8C93A8', 5) + P(f'M{cx - 29} {by - 44}h58', None, 6)


art('mielies_nine_pots', S(100, 166, 90), pot_of(36, 160, 3), pot_of(100, 160, 3), pot_of(164, 160, 3))


def two_rows(a, ka, b, kb, ca=None, cb=None, step=None, r=None):
    """Two rows lined up from the left, one under the other, to compare."""
    m = max(a, b)
    step = step or min(34, 172 / m)
    r = r or step * .42
    o = R(6, 40, 188, 56, WHITE, rx=10) + R(6, 104, 188, 56, WHITE, rx=10)
    o += ''.join(ic(ka, 14 + step * (i + .5), 68, r, ca) for i in range(a))
    o += ''.join(ic(kb, 14 + step * (i + .5), 132, r, cb) for i in range(b))
    return o


art('apples_eight_pears_five', two_rows(8, 'apple', 5, 'pear'))
def mat_rows(n, y, col, per=7, step=25, r=10):
    return R(6, y, 188, 76, WHITE, rx=12) + ''.join(ic('marble', 24 + step * (i % per), y + 22 + 32 * (i // per), r, col) for i in range(n))


art('marbles_thirteen_ten', mat_rows(13, 16, SKY), mat_rows(10, 108, PK))
art('sweets_thirteen', S(100, 176, 80), many('sweet', 13, (14, 30, 172, 140), 20, cols=5))
art('oranges_fourteen', S(100, 176, 80), many('orange', 14, (14, 30, 172, 140), 20, cols=5))
art('apples_red_green_mix', many('apple', 7, (14, 30, 172, 140), 26, cols=4, colors=[RED, GREEN, RED, GREEN, RED, RED, GREEN]))
art('apples_two_plus_one', S(100, 150, 80), ic('apple', 34, 104, 22), ic('apple', 78, 104, 22), plus(116, 104), ic('apple', 160, 104, 22))
art('apple_red', S(100, 180, 56), ic('apple', 100, 104, 70))
art('apple_green', S(100, 180, 56), ic('apple', 100, 104, 70, GREEN))


def bowl(cx, by, w=120, col=B):
    return P(f'M{cx - w / 2} {by - w * .38}h{w}q0 {r1(w * .38):g} -{w / 2} {r1(w * .38):g}t-{w / 2} -{r1(w * .38):g}z', col, 5)


art('apple_in_bowl', S(100, 166, 70), ic('apple', 100, 112, 26), bowl(100, 160, 130))
art('apple_next_to_bowl', S(100, 166, 90), bowl(80, 160, 120), ic('apple', 168, 132, 24))


# ---------------------------------------------------------------- beans in tens
def bean_tens(t, o_, cols=6):
    """Bean cards of ten (beans in a column) and loose beans."""
    rows = -(-t // cols)
    per = min(cols, t)
    gx = 158 / (per + (1 if o_ else 0))
    hh = min(150, (170 - 12 * (rows - 1)) / rows)
    out, pts, frames = '', [], ''
    for i in range(t):
        rr, cc = divmod(i, cols)
        x = 12 + gx * (cc + .5)
        top = 100 - (rows * hh + (rows - 1) * 12) / 2 + rr * (hh + 12)
        frames += f'M{r1(x - gx * .3):g} {r1(top):g}h{r1(gx * .6):g}v{r1(hh):g}h{r1(-gx * .6):g}z'
        pts += [(x, top + hh / 10 * (j + .5)) for j in range(10)]
    out += P(frames, '#FFF3DE', 3)
    d = min(hh / 10 * .8, gx * .5)
    out += capdots([('#B5573C', pts)], d, 2.5)
    if o_:
        out += capdots([('#B5573C', [(180, 100 + (j - (o_ - 1) / 2) * 18) for j in range(o_)])], 12, 2.5)
    return out


art('beans_twelve_tens_three', bean_tens(12, 3))


def ring_tens(t, o_, kind='bean'):
    out = ''
    for i in range(t):
        cx, cy = 50 + (i % 2) * 88, 52 + (i // 2) * 86
        out += hoop(cx - 42, cy - 38, 84, 76, BLUE, 3.5) + many(kind, 10, (cx - 32, cy - 26, 64, 52), 9, cols=4)
    cx, cy = 50 + (t % 2) * 88, 52 + (t // 2) * 86
    return out + many(kind, o_, (cx - 32, cy - 26, 64, 52), 9, cols=3)


art('beans_in_tens', ring_tens(3, 5))


def bean_pile(n, seed=7):
    pts, r = layout(n, (24, 30, 152, 136), 10, cols=7)
    pts = jitter(pts, r, .35)
    return S(100, 180, 86) + E(100, 102, 90, 76, '#F4E4C8', 4) + ''.join(ic('bean', x, y, r * .95) for x, y in pts)


art('beans_thirty_two', bean_pile(32))


# ---------------------------------------------------------------- boxes, blocks, money, tools
art('box_medium', S(100, 182, 55), R(53, 86, 94, 94, TAN, rx=4), P('M53 108h94', None, 4))


def box3d(x, by, w, hh, dep, cols=('#E8C08A', '#D9A066', '#C98E50')):
    """A box seen from the front and a little from above: three flat faces."""
    top, front, side = cols
    t = by - hh
    return (P(f'M{x} {t}l{dep} -{dep * .6:g}h{w}l-{dep} {dep * .6:g}z', top, 5) + R(x, t, w, hh, front, rx=2, sw=5)
            + P(f'M{x + w} {t}l{dep} -{dep * .6:g}v{hh}l-{dep} {dep * .6:g}z', side, 5))


art('box_shape', S(100, 176, 70), box3d(30, 170, 112, 86, 30))
art('cube_block', S(100, 176, 60), box3d(44, 170, 90, 90, 26, (Y, GOLD, ORANGE)), P('M60 110h58v44h-58z', None, 3, 'opacity=".3"'))
art('box_square', S(100, 176, 66), box3d(40, 170, 100, 64, 24, ('#9DC3F0', B, '#3E7BD8')), P('M40 128h100', None, 4))
art('box_tower_seven', S(100, 186, 50), *[box3d(68 - (i % 2) * 6 + 3, 182 - i * 24, 56, 24, 10, ('#E8C08A', TAN if i % 2 else '#E0B070', '#C98E50')) for i in range(7)])


def box_net():
    """A box opened out flat: its six faces, each a different colour."""
    faces = [(70, 14, 60, 40), (14, 54, 56, 60), (70, 54, 60, 60), (130, 54, 56, 60), (70, 114, 60, 40), (70, 154, 60, 38)]
    cols = [Y, GREEN, B, PK, ORANGE, PURPLE]
    return ''.join(R(x, y, w, hh, c, sw=4) for (x, y, w, hh), c in zip(faces, cols))


art('box_flat_faces', box_net())
art('coins_r2_seven', *[coin('r2', 34 + i * 44, 70, 20) for i in range(4)], *[coin('r2', 56 + i * 44, 130, 20) for i in range(3)])


def jumps(x1, x2, y, stops, col=RED, hmax=36):
    """Hops along a number line from x1 to x2, landing at each stop (a
    fraction of the way along)."""
    d, a = '', 0
    for b in stops:
        xa, xb = x1 + (x2 - x1) * a, x1 + (x2 - x1) * b
        d += f'M{r1(xa):g} {y - 3}Q{r1((xa + xb) / 2):g} {r1(y - 3 - min(hmax, (xb - xa) * .6) * 2):g} {r1(xb):g} {y - 3}'
        a = b
    return P(d, None, 4, f'stroke="{col}"')


art('money_and_number_line', coin('r5', 46, 54, 26), coin('r2', 104, 54, 22), coin('r1', 150, 54, 19),
    numline(14, 186, 150, 0, 8, 1), jumps(14, 186, 150, [5 / 8]), jumps(14 + 172 * 5 / 8, 186, 150, [2 / 3], BLUE), jumps(14 + 172 * 7 / 8, 186, 150, [1], GREEN))
art('arrays_and_lines', R(36, 14, 128, 82, WHITE, rx=10), rings([(r1(54 + i * 23), r1(34 + j * 21)) for j in range(3) for i in range(5)], 7.5, RED, 3),
    numline(14, 186, 160, 0, 15, 5), jumps(14, 186, 160, [1 / 3, 2 / 3, 1]))
art('counters_beads_drawing', many('counter', 3, (8, 18, 90, 60), 16), paper(110, 14, 78, 72), rings([(130, 40), (150, 40), (170, 40), (140, 62), (160, 62)], 6, INK, 0),
    bead_string([RED] * 5 + [WHITE] * 5, 140, 14, 186))
