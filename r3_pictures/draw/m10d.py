# Grades R-3 maths pictures, batch 10d (2026-12 maths packs): fractions,
# flat shapes and solids, containers and capacity, balances and mass,
# lengths, clouds and sizes.
from sk import *
from nature import cloud, tree
from g_shapes import shp
from g_maths import ruler as ruler_strip
import math


def at(b, x, y, s):
    """A body drawn on the 200 box, scaled by s and centred at (x, y)."""
    return g(round(x - 100 * s, 1), round(y - 100 * s, 1), s, b)


def n1(v):
    return f'{round(v, 1):g}'


# ---------------------------------------------------------------- fractions
def bar(n, k, light=WHITE):
    return S(100, 160, 80) + frac_rect(n, k, 18, 64, 164, 72, col=BLUE, light=light)


def circ(n, k, light=WHITE):
    return S(100, 176, 70) + frac_circle(n, k, 100, 100, 70, BLUE, light)


def circ_cut(angles, light=WHITE, cx=100, cy=100, r=70):
    """A circle cut from the centre into parts of the given sizes (degrees)."""
    o = S(100, 176, 70) + C(cx, cy, r, light)
    a = -90
    d = ''
    for v in angles:
        t = math.radians(a)
        d += f'M{cx} {cy} L{n1(cx + r * math.cos(t))} {n1(cy + r * math.sin(t))}'
        a += v
    return o + P(d, None, 5)


def grid(n, k, x, y, w, hh, col, light, rx=6, layout=None):
    cols, rows = layout or {4: (2, 2), 6: (3, 2)}.get(n, (n, 1))
    cw, ch = w / cols, hh / rows
    o = R(x, y, w, hh, light, rx=rx)
    for i in range(k):
        r_, c_ = divmod(i, cols)
        o += R(n1(x + c_ * cw), n1(y + r_ * ch), n1(cw), n1(ch), col, sw=0)
    o += R(x, y, w, hh, None, rx=rx)
    d = ''.join(f'M{n1(x + w * i / cols)} {y}V{y + hh}' for i in range(1, cols))
    d += ''.join(f'M{x} {n1(y + hh * j / rows)}H{x + w}' for j in range(1, rows))
    return o + P(d, None, 5)


def rect(n, k, light=WHITE, layout=None):
    return S(100, 166, 80) + grid(n, k, 25, 50, 150, 100, BLUE, light, layout=layout)


def rect_lines(d, light=WHITE):
    return S(100, 166, 80) + R(25, 50, 150, 100, light, rx=6) + P(d, None, 5)


def square(n, k, layout=None):
    return S(100, 176, 70) + grid(n, k, 30, 30, 140, 140, PURPLE, WHITE, rx=0, layout=layout)


art('bar_equal_fifths', bar(5, 0, Y))
art('bar_fifths', bar(5, 1))
art('bar_five_eighths', bar(8, 5))
art('bar_four_sixths_shaded', bar(6, 4))
art('bar_one_quarter', bar(4, 1))
art('bar_one_third', bar(3, 1))
art('bar_three_eighths', bar(8, 3))
art('bar_three_fifths', bar(5, 3))
art('bar_three_quarters', bar(4, 3))
art('bar_two_quarters', bar(4, 2))
art('bar_two_sixths', bar(6, 2))

art('circle_equal_quarters', circ(4, 0, Y))
art('circle_fifths', circ(5, 0))
art('circle_five_equal', circ(5, 0))
art('circle_four_equal', circ(4, 0))
art('circle_thirds', circ(3, 0))
art('circle_four_eighths', circ(8, 4))
art('circle_one_half_coloured', circ(2, 1))
art('circle_three_eighths', circ(8, 3))
art('circle_three_quarters', circ(4, 3))
art('circle_five_unequal', circ_cut([110, 40, 90, 50, 70]))
art('circle_unequal_parts', circ_cut([180, 125, 55], Y))

art('rect_equal_thirds', rect(3, 0, Y))
art('rect_fifths', rect(5, 0))
art('rect_halves', rect(2, 0))
art('rect_two_equal', rect(2, 0))
art('rect_one_half', rect(2, 1))
art('rect_one_quarter', rect(4, 1))
art('rect_one_third', rect(3, 1))
art('rect_quarters', rect(4, 0))
art('rect_thirds', rect(3, 0))
art('rect_three_equal', rect(3, 0))
art('rect_three_sixths', rect(6, 3))
art('rect_two_thirds', rect(3, 2))
art('rect_three_unequal', rect_lines('M55 50V150M95 50V150'))
art('rect_unequal_parts', rect_lines('M75 50V150M75 100H175', Y))

art('square_one_half', square(2, 1, (1, 2)))
art('square_one_half_shaded', S(100, 176, 70), R(30, 30, 140, 140, WHITE), P('M30 30 L170 170 L30 170 Z', PURPLE, 0), P('M30 30 L170 170', None, 6), R(30, 30, 140, 140, None))
alias('square_one_quarter_shaded', 'square_one_quarter')
art('square_one_third', square(3, 1))
art('square_one_third_shaded', square(3, 1))
art('square_thirds', square(3, 0))
art('square_two_quarters', square(4, 2))
art('triangle_one_half', S(100, 176, 70), P('M100 30 L174 160 L26 160 Z', WHITE), P('M100 30 L100 160 L26 160 Z', PURPLE, 0), P('M100 30 L174 160 L26 160 Z M100 30 V160'))


def frac_card(n):
    """One part of a whole shared among n, with its fraction on a card."""
    return (S(100, 190, 60) + frac_circle(n, 1, 100, 78, 62, ORANGE, CREAM) + R(56, 148, 88, 46, WHITE, rx=12)
            + text(f'1/{n}', 100, 182, 26))


for nm, n in (('half', 2), ('third', 3), ('quarter', 4), ('fifth', 5), ('sixth', 6), ('eighth', 8)):
    art('fraction_one_' + nm, frac_card(n))


# ---------------------------------------------------------------- flat shapes
def shape_only(kind, col, sz=120, cx=100, cy=100):
    return S(100, 180, 64 * sz / 120) + shp(kind, cx, cy, sz, col=col, face=False)


def tri(pts, col, sw=None):
    return P('M' + ' L'.join(f'{x} {y}' for x, y in pts) + ' Z', col, sw)


SHC = {'blue': BLUE, 'red': RED, 'yellow': GOLD, 'orange': ORANGE, 'green': GREEN}
for kind, cols in (('circle', ('blue', 'red', 'yellow', 'orange')), ('square', ('green', 'yellow')), ('triangle', ('blue', 'red', 'yellow')),
                   ('rectangle', ('blue', 'green', 'red'))):
    for c in cols:
        art(f'{kind}_{c}', shape_only(kind, SHC[c]))
alias('square_red', 'red_square')
art('circle_small', S(100, 140, 30), shp('circle', 100, 110, 56, col=BLUE, face=False))
art('triangle_small', S(100, 140, 34), shp('triangle', 100, 104, 60, col=GREEN, face=False))
art('triangle_thin', S(100, 182, 36), tri([(100, 18), (130, 176), (70, 176)], ORANGE))
art('triangle_point_up', S(100, 176, 70), tri([(100, 34), (172, 162), (28, 162)], GREEN))
art('triangle_point_down', S(100, 176, 70), tri([(28, 38), (172, 38), (100, 166)], GREEN))
art('rectangle_long', S(100, 136, 86), R(12, 78, 176, 44, GOLD, rx=6))
art('shape_triangle_green', shape_only('triangle', GREEN))
for c in ('blue', 'red', 'yellow'):
    alias('shape_circle_' + c, 'circle_' + c)
alias('shape_triangle_blue', 'triangle_blue')
for k in ('circle', 'square', 'triangle', 'rectangle', 'oval'):
    alias('shape_' + k, k)
alias('shape_star', 'star')
alias('circle_triangle_square', 'shapes_three')


def corners(pts, col=RED):
    return ''.join(C(x, y, 7, col, 3) for x, y in pts)


art('triangle_and_circle', S(100, 160, 86), tri([(56, 52), (96, 140), (16, 140)], GREEN), corners([(56, 52), (96, 140), (16, 140)]),
    C(146, 98, 42, BLUE))
art('shapes_2d_set', shp('square', 54, 56, 70, face=False), shp('rectangle', 146, 56, 66, face=False), shp('triangle', 54, 142, 70, face=False),
    shp('circle', 146, 146, 76, face=False))
art('shapes_colours_all', shp('circle', 54, 56, 74, col=RED), shp('square', 146, 56, 70, col=BLUE), shp('triangle', 54, 138, 70, col=GOLD),
    shp('rectangle', 146, 146, 64, col=GREEN))
art('shapes_mixed', shp('circle', 40, 46, 50, col=RED, face=False), shp('square', 102, 44, 46, col=BLUE, face=False), shp('triangle', 162, 50, 50, col=GOLD, face=False),
    shp('triangle', 42, 112, 46, col=GREEN, face=False), shp('circle', 104, 112, 46, col=GOLD, face=False), shp('square', 160, 116, 44, col=RED, face=False),
    shp('square', 70, 166, 38, col=GREEN, face=False), shp('circle', 136, 166, 40, col=BLUE, face=False))


def tray(x, y, w, hh, col):
    return R(x, y, w, hh, col, rx=16)


art('shapes_sorted_circles_squares', tray(8, 24, 88, 154, B), tray(104, 24, 88, 154, PK),
    *[C(52 + dx, 52 + dy, 18, c) for (dx, dy), c in zip(((-20, 0), (20, 0), (-20, 46), (20, 46), (0, 92)), (RED, BLUE, GOLD, GREEN, RED))],
    *[R(148 + dx - 16, 52 + dy - 16, 32, 32, c, rx=3) for (dx, dy), c in zip(((-20, 0), (20, 0), (-20, 46), (20, 46)), (GOLD, GREEN, BLUE, RED))])
art('shape_bug', S(100, 184, 70), P('M82 50 Q70 24 56 22 M118 50 Q130 24 144 22', None, 5), C(56, 22, 6, INK, 0), C(144, 22, 6, INK, 0),
    E(52, 112, 40, 26, '#BFE8F7', extra='transform="rotate(-25 52 112)"'), E(148, 112, 40, 26, '#BFE8F7', extra='transform="rotate(25 148 112)"'),
    C(100, 126, 50, GREEN), P('M100 80 V174', None, 4, 'opacity=".4"'), C(100, 62, 28, DGREEN), C(88, 58, 9, WHITE, 4), C(112, 58, 9, WHITE, 4),
    dot(88, 59, 4), dot(112, 59, 4), C(80, 118, 8, Y, 0), C(120, 140, 8, Y, 0), C(118, 108, 6, Y, 0), C(82, 148, 6, Y, 0))


def mini_shape(kind, x, y, r, col):
    if kind == 'circle':
        return C(n1(x), n1(y), n1(r), col, 3)
    if kind == 'square':
        return R(n1(x - r), n1(y - r), n1(2 * r), n1(2 * r), col, rx=2, sw=3)
    return P(f'M{n1(x)} {n1(y - r)} L{n1(x + r * 1.1)} {n1(y + r * .85)} L{n1(x - r * 1.1)} {n1(y + r * .85)} Z', col, 3)


def chart_rows(rows):
    o = R(8, 22, 184, 156, WHITE, rx=10) + P('M50 22 V178', None, 4)
    hh = 156 / len(rows)
    for i, (kind, n, col) in enumerate(rows):
        y = 22 + hh * (i + .5)
        if i:
            o += P(f'M8 {n1(22 + hh * i)} H192', None, 3, 'opacity=".35"')
        o += mini_shape(kind, 29, y, 13, col)
        o += ''.join(mini_shape(kind, 66 + j * 21, y, 8, col) for j in range(n))
    return o


art('shape_chart_stickers', chart_rows([('circle', 6, RED), ('triangle', 5, GREEN), ('square', 4, BLUE)]))


def column_graph(cols):
    o = R(8, 10, 184, 180, WHITE, rx=10) + P('M24 150 H176', None, 5)
    for i, (kind, n, col) in enumerate(cols):
        x = 52 + i * 48
        o += ''.join(mini_shape(kind, x, 133 - j * 28, 12, col) for j in range(n))
        o += mini_shape(kind, x, 170, 10, WHITE)
    return o


art('shape_graph', column_graph([('circle', 3, RED), ('triangle', 4, GREEN), ('square', 2, BLUE)]))


def magnifier(cx, cy, r):
    return (P(f'M{n1(cx + r * .7)} {n1(cy + r * .7)} L{n1(cx + r * 1.5)} {n1(cy + r * 1.5)}', None, 22) +
            P(f'M{n1(cx + r * .74)} {n1(cy + r * .74)} L{n1(cx + r * 1.46)} {n1(cy + r * 1.46)}', None, 12, f'stroke="{BROWN}"') +
            C(cx, cy, r, None, 12))


art('shape_detective', S(100, 186, 80), shp('square', 150, 56, 52, col=RED, face=False), shp('circle', 44, 150, 50, col=GOLD, face=False),
    C(86, 86, 54, '#E3F5FD'), tri([(86, 52), (118, 110), (54, 110)], GREEN), corners([(86, 52), (118, 110), (54, 110)]), magnifier(86, 86, 54))
art('triangles_hidden_5', R(8, 8, 184, 184, B, rx=16), C(118, 36, 16, MOONY), P('M8 150 L60 62 L112 150 Z', '#B9BDC8'), R(8, 150, 184, 42, G, sw=0),
    P('M8 150 H192', None, 4), P('M144 150 L144 102', None, 6, f'stroke="{BROWN}"'), tri([(144, 48), (164, 106), (124, 106)], DGREEN),
    P('M174 150 L174 120', None, 6, f'stroke="{BROWN}"'), tri([(174, 82), (186, 124), (162, 124)], DGREEN),
    tri([(96, 112), (138, 176), (54, 176)], ORANGE), P('M96 112 V84', None, 4), tri([(96, 84), (120, 92), (96, 100)], RED, 4), R(8, 8, 184, 184, None, rx=16))


# ---------------------------------------------------------------- solids and balls
alias('ball_inside_box', 'ball_in_box')
art('ball_box_cylinder', trio('ball', 'box', 'cylinder'))
art('ball_box_tin_row', trio('ball', 'box', 'tin'))
art('ball_box_tin', trio('ball', 'box', 'tin', s=.34, y=86), P('M20 158 Q36 176 52 158', None, 5, f'stroke="{RED}"'), arrow(52, 158, 56, 150, RED, 5),
    arrow(80, 166, 122, 166, BLUE, 5), P('M144 150 Q158 162 172 150', None, 5, f'stroke="{RED}"'), arrow(144, 174, 184, 174, BLUE, 5))
art('ball_big', S(100, 186, 60), thing('ball', 100, 104, 1))
art('ball_small', S(100, 150, 26), thing('ball', 100, 120, .42))
art('ball_red', S(100, 182, 56), C(100, 108, 64, RED), P('M62 88 Q72 62 98 54', None, 8, f'stroke="{WHITE}"'))
art('ball_shape', S(100, 182, 56), C(100, 108, 64, BLUE), E(100, 108, 64, 20, None, 4, 'stroke-dasharray="8 8" opacity=".5"'), P('M64 84 Q74 60 98 54', None, 8, f'stroke="{WHITE}"'))
art('ball_on_ground', R(8, 8, 184, 184, B, rx=16), R(8, 140, 184, 52, G, sw=0), P('M8 140 H192', None, 4), S(100, 156, 36), thing('ball', 100, 112, .44),
    R(8, 8, 184, 184, None, rx=16))


def balls(n, s=.42):
    gap = 64
    return S(100, 150, 30 * n + 10) + ''.join(thing('ball', 100 + (i - (n - 1) / 2) * gap, 110, s) for i in range(n))


art('balls_1', balls(1))
art('balls_2', balls(2))
art('balls_3', balls(3))


def loop(cx, cy, w, hh):
    return E(cx, cy, w, hh, '#FFF1D6', 4, 'stroke-dasharray="10 8"')


art('balls_groups_of_two_three', *[loop(36 + i * 64, 100, 30, 52) for i in range(3)],
    *[thing('ball', 36 + i * 64, 76 + j * 48, .2) for i in range(3) for j in range(2)])
art('ball_pattern_sport', *[thing('ball' if i % 2 == 0 else 'rugby_ball', 30 + (i % 4) * 47, 66 + (i // 4) * 70, .25) for i in range(8)])
art('object_cone', S(100, 176, 64), P('M100 26 L158 156 Q100 186 42 156 Z', ORANGE), P('M42 156 Q100 132 158 156', None, 4, 'opacity=".5"'),
    P('M86 64 L68 150', None, 7, f'stroke="{WHITE}" opacity=".6"'))
for o_ in ('ball', 'balloon', 'book', 'box', 'brick', 'car', 'cow', 'dice', 'feather', 'grape', 'leaf', 'marble', 'orange', 'paper', 'pencil',
           'rock', 'shoe', 'tin', 'watermelon', 'cylinder'):
    alias('object_' + o_, o_)


# ---------------------------------------------------------------- clouds
def cloud_at(cx, cy, s, fill=WHITE):
    return cloud(round(cx - 2 * s, 1), round(cy + 15 * s, 1), s, fill)


def cloud_w(cx, cy, w, hh, fill=WHITE):
    """A cloud of any width: flat bottom, round bumps along the top."""
    x0, x1, yb, yt = cx - w / 2, cx + w / 2, cy + hh / 2, cy - hh / 2
    n = max(2, round((w - hh) / 40))
    d = f'M{n1(x0 + hh * .4)} {n1(yb)} Q{n1(x0)} {n1(yb)} {n1(x0)} {n1(cy + hh * .1)} Q{n1(x0)} {n1(yt + hh * .3)} {n1(x0 + hh * .32)} {n1(yt + hh * .36)}'
    xa = x0 + hh * .32
    step = (w - hh * .64) / n
    for i in range(n):
        xb = xa + step
        r = step * (.56 if i % 2 == 0 else .7)
        d += f' A{n1(r)} {n1(r)} 0 0 1 {n1(xb)} {n1(yt + hh * .36)}'
        xa = xb
    d += f' Q{n1(x1)} {n1(yt + hh * .3)} {n1(x1)} {n1(cy + hh * .1)} Q{n1(x1)} {n1(yb)} {n1(x1 - hh * .4)} {n1(yb)} Z'
    return P(d, fill)


def sky_panel(*parts):
    return R(8, 8, 184, 184, B, rx=16) + ''.join(parts) + R(8, 8, 184, 184, None, rx=16)


for nm, s in (('cloud_huge', 1.22), ('cloud_big', .98), ('cloud_medium', .74), ('cloud_small', .5), ('cloud_tiny', .3)):
    art(nm, S(100, round(100 + 60 * s), round(40 * s + 6)), cloud_at(100, 100, s))
art('cloud_long', S(100, 150, 80), cloud_w(100, 108, 180, 50))
art('cloud_short', S(100, 150, 40), cloud_w(100, 108, 92, 50))
art('cloud_group_2', cloud_at(56, 100, .5), cloud_at(144, 100, .5))
art('cloud_group_5', cloud_at(52, 52, .42), cloud_at(146, 52, .42), cloud_at(100, 104, .42), cloud_at(52, 154, .42), cloud_at(146, 154, .42))
art('clouds_big_to_small', cloud_at(46, 104, .54), cloud_at(124, 116, .38), cloud_at(176, 124, .24))
art('clouds_small_to_big', cloud_at(24, 124, .24), cloud_at(76, 116, .38), cloud_at(154, 104, .54))
art('clouds_three_sizes', sky_panel(cloud_at(70, 56, .62), cloud_at(150, 110, .4), cloud_at(56, 146, .26)))
art('clouds_story_sky', sky_panel(C(160, 44, 20, MOONY), cloud_at(64, 46, .44), cloud_at(132, 92, .5), cloud_at(52, 118, .32),
                                  R(8, 156, 184, 36, G, sw=0), P('M8 156 H192', None, 4), cloud_at(156, 140, .26)))

# ---------------------------------------------------------------- cups, jugs, bottles
CUP = 'M46 70 L154 70 L142 156 Q138 170 122 170 L78 170 Q62 170 58 156 Z'


def cup_body(col=B):
    return P('M140 90 Q176 90 172 118 Q168 142 136 140', None, 8) + P(CUP, col) + P('M50 86 L150 86', None, 4, 'opacity=".4"')


for c, col in (('blue', BLUE), ('green', GREEN), ('red', RED)):
    art('cup_' + c, S(100, 178, 56), cup_body(col))
art('cup_big', S(100, 186, 64), at(cup_body(), 100, 100, 1.1))
art('cup_small', S(100, 160, 26), at(cup_body(), 100, 126, .42))
alias('cup_icon', 'cup')


def straws(n):
    cols = [RED, BLUE, GREEN, ORANGE, PURPLE, ROSE]
    o = ''
    for i in range(n):
        t = (i - (n - 1) / 2) / max(1, n - 1)
        x2, y2 = 100 + t * 96, 26 + abs(t) * 30
        d = f'M{n1(100 + t * 30)} 130 L{n1(x2)} {n1(y2)}'
        o += P(d, None, 13) + P(d, None, 6, f'stroke="{cols[i % 6]}"')
    return o


for n in (3, 4, 5, 6):
    art(f'cup_straws_{n}', S(100, 182, 46), straws(n), at(cup_body(), 100, 130, .62))


def pair_of(a, b, s=.46, y=106):
    return S(100, y + 100 * s - 6, 86) + thing(a, 54, y, s) + thing(b, 148, y, s)


art('cup_inside_bag', S(100, 184, 70), P('M62 96 Q62 34 100 34 Q138 34 138 96', None, 8), thing('cup', 100, 84, .5), R(34, 92, 132, 88, '#C98E50', rx=14),
    P('M34 108 H166', None, 4, 'opacity=".3"'))
art('cup_next_to_bag', pair_of('cup', 'bag'))
art('cup_next_to_jug', pair_of('cup', 'jug'))
art('cup_on_jug', S(100, 182, 52), thing('jug', 100, 124, .58), thing('cup', 100, 66, .3))
art('cup_next_to_plate', S(100, 158, 90), thing('plate', 70, 116, .66), thing('cup', 160, 106, .36))
art('cup_on_plate', S(100, 172, 82), thing('plate', 100, 116, .96), thing('cup', 100, 92, .42))
art('cups_equal_2_2_2', *[R(10 + i * 62, 34, 56, 132, Y, rx=12) + thing('cup', 38 + i * 62, 70, .24) + thing('cup', 38 + i * 62, 130, .24) for i in range(3)])
art('cups_four_saucers_four', *[thing('cup', 28 + i * 48, 62, .3) for i in range(4)], *[E(28 + i * 48, 140, 22, 8, WHITE, 4) + E(28 + i * 48, 139, 10, 3.5, None, 3, 'opacity=".5"') for i in range(4)])
art('cups_two_plus_two', thing('cup', 26, 104, .22), thing('cup', 66, 104, .22), P('M100 92 V116 M88 104 H112', None, 6), thing('cup', 136, 104, .22), thing('cup', 176, 104, .22))
art('jug_and_cups', S(100, 182, 88), g(-38, 0, 1, jug(.55, cx=100, hh=112, w=72)), thing('cup', 132, 140, .22), thing('cup', 172, 140, .22), thing('cup', 152, 96, .22),
    thing('spoon', 160, 44, .3))
art('jug_five_glasses', S(100, 182, 88), g(-38, 0, 1, jug(1, cx=100, hh=112, w=72)), *[thing('glass', 132 + (i % 2) * 34, 42 + (i // 2) * 48, .2) for i in range(4)],
    thing('glass', 149, 156, .2))
for o_ in ('bottle', 'bucket', 'cup', 'kettle', 'pot', 'spoon'):
    alias('container_' + o_, o_)


def bottle_cap(cx, cy, w, col=BLUE, k=.55):
    h_ = w * k
    x = cx - w / 2
    return (R(n1(x), n1(cy - h_ / 2), n1(w), n1(h_), col, rx=n1(w * .1)) + R(n1(x - 4), n1(cy - h_ / 2), n1(w + 8), n1(h_ * .22), col, rx=3, sw=5)
            + P(''.join(f'M{n1(x + w * i / 7)} {n1(cy - h_ * .2)}V{n1(cy + h_ / 2 - 6)}' for i in range(1, 7)), None, 3, 'opacity=".45"'))


art('container_bottle_cap', S(100, 150, 56), bottle_cap(100, 112, 90))
art('container_cap', S(100, 150, 56), bottle_cap(100, 112, 90))
art('container_egg_cup', S(100, 178, 50), P('M64 64 Q64 132 100 136 Q136 132 136 64 Z', GOLD), R(88, 134, 24, 20, GOLD, rx=4), E(100, 164, 42, 12, GOLD), E(100, 64, 36, 10, '#FFE7A8'))


def bottle_s(cx, bottom, s):
    return thing('bottle', cx, bottom - 78 * s, s)


def label(words_, cx, y, w=112, hh=32):
    return R(n1(cx - w / 2), y, w, hh, WHITE, rx=10) + text(words_, cx, y + hh / 2 + 7, min(15, fit(words_, w - 20, 15)))


art('bottle_1_litre', bottle_s(100, 150, .64), label('1 litre', 100, 158))
art('bottle_2_litres', bottle_s(100, 150, .84), label('2 litres', 100, 158))
art('bottle_500_ml', bottle_s(100, 150, .46), label('500 ml', 100, 158))
art('bottles_one_litre_two', bottle_s(56, 150, .64), bottle_s(144, 150, .64), label('1 litre', 56, 158, 80), label('1 litre', 144, 158, 80))
art('bottle_three_cups', S(100, 182, 84), bottle_s(56, 180, .8), *[thing('cup', 148, 40 + i * 54, .27) for i in range(3)])


def cap_top(cx, cy, r, col):
    return C(n1(cx), n1(cy), n1(r), col, max(3, r * .1)) + C(n1(cx), n1(cy), n1(r * .66), None, max(2, r * .06), 'opacity=".4"')


art('bottle_top_red_one', S(100, 172, 56), cap_top(100, 100, 62, RED))
art('bottle_top_yellow_one', S(100, 172, 56), cap_top(100, 100, 62, GOLD))
art('bottle_top_red_two', S(100, 156, 48), bottle_cap(100, 108, 84, RED, .78))
art('bottle_top_yellow_two', S(100, 156, 48), bottle_cap(100, 108, 84, GOLD, .78))


def circles_path(pts, r):
    return ''.join(f'M{n1(x - r)} {n1(y)}a{n1(r)} {n1(r)} 0 1 0 {n1(2 * r)} 0a{n1(r)} {n1(r)} 0 1 0 {n1(-2 * r)} 0' for x, y in pts)


def dots_path(pts, w, col):
    """Many small outlined dots in two short paths (round caps)."""
    d = ''.join(f'M{n1(x)} {n1(y)}h0' for x, y in pts)
    return P(d, None, w + 4) + P(d, None, w, f'stroke="{col}"')


FIVE = [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)]
art('bottle_tops_eight_fives', *[C(30 + (i % 4) * 47, 62 + (i // 4) * 76, 22, '#FFF1D6', 3, 'stroke-dasharray="6 6"')
                                  + P(circles_path([(30 + (i % 4) * 47 + dx * 10, 62 + (i // 4) * 76 + dy * 10) for dx, dy in FIVE], 5.5), (RED, GOLD)[i % 2], 3)
                                  for i in range(8)])


def ten_group(x, y):
    return R(x, y, 48, 24, '#FFF1D6', rx=6, sw=3)


art('bottle_tops_twelve_tens', *[ten_group(12 + (i % 3) * 62, 22 + (i // 3) * 42) for i in range(12)],
    dots_path([(12 + (i % 3) * 62 + 6 + c * 9, 22 + (i // 3) * 42 + 7 + r * 10) for i in range(12) for r in range(2) for c in range(5)], 8, RED))


def sack(x, y, w, hh, col='#E8D2A6'):
    return P(f'M{n1(x + w * .3)} {n1(y)} Q{n1(x)} {n1(y + hh * .3)} {n1(x)} {n1(y + hh * .7)} Q{n1(x)} {n1(y + hh)} {n1(x + w / 2)} {n1(y + hh)} Q{n1(x + w)} {n1(y + hh)} {n1(x + w)} {n1(y + hh * .7)} Q{n1(x + w)} {n1(y + hh * .3)} {n1(x + w * .7)} {n1(y)} Z', col, 3)


art('bottle_tops_twenty_bags', *[sack(14 + (i % 5) * 36, 18 + (i // 5) * 44, 28, 36) for i in range(20)],
    P(''.join(f'M{n1(14 + (i % 5) * 36 + 8)} {n1(18 + (i // 5) * 44 + 2)}h12' for i in range(20)), None, 4, f'stroke="{BLUE}"'),
    dots_path([(14 + (i % 5) * 36 + 14 + dx, 18 + (i // 5) * 44 + dy) for i in range(20) for dx, dy in ((-6, 28), (2, 29), (10, 27), (-2, 21), (6, 20))], 5, RED))


def pencil_box(x, y):
    return R(x, y + 10, 24, 30, BLUE, rx=3, sw=3) + P(f'M{x + 2} {y + 10}' + 'l2 -9l2 9' * 5, GOLD, 2.5)


art('pencil_boxes_eighteen', *[pencil_box(14 + (i % 6) * 30, 26 + (i // 6) * 52) for i in range(18)])


# ---------------------------------------------------------------- measuring tools
def scale_body(load=''):
    return (R(38, 112, 124, 68, RED, rx=12) + C(100, 148, 24, WHITE, 4) + P('M84 148 a16 16 0 0 1 32 0', None, 3, 'opacity=".5"') + P('M100 148 L112 134', None, 5)
            + R(94, 100, 12, 12, DGREY, sw=4) + load + P('M30 84 L170 84 Q160 104 100 104 Q40 104 30 84 Z', GREY))


art('scale', S(100, 186, 70), scale_body())
art('mass', S(100, 186, 70), thing('apple', 76, 70, .24), thing('apple', 124, 70, .24), thing('apple', 100, 58, .24), scale_body())


def jug_body(level=.6):
    return g(-20, 0, 1, jug(level, cx=100, hh=120, w=80))


art('capacity', S(100, 182, 80), jug_body(.6), thing('cup', 160, 146, .32))
art('ruler', S(100, 156, 84), ruler_strip(0, y=78))
art('length', S(100, 166, 84), ruler_strip(0, y=100), arrow(60, 66, 20, 66, RED), arrow(140, 66, 180, 66, RED), P('M60 66 H140', None, 6, f'stroke="{RED}"'))
art('ruler_scale_jug', at(ruler_strip(0, y=78), 100, 42, .62), at(scale_body(), 54, 120, .5), at(S(100, 182, 80) + jug_body(.6), 150, 120, .5))


def pencil(x, y, ln):
    return (R(x + 4, y - 8, ln - 20, 16, GOLD, rx=3, sw=4) + P(f'M{x + ln - 16} {y - 8} L{x + ln} {y} L{x + ln - 16} {y + 8} Z', CREAM, 4)
            + P(f'M{x + ln - 5} {y - 3} L{x + ln} {y} L{x + ln - 5} {y + 3} Z', INK, 0) + R(x - 4, y - 8, 10, 16, PK, rx=2, sw=4))


def clip(x, y, w):
    return P(f'M{x + 3} {y - 6} H{x + w - 6} Q{x + w} {y - 6} {x + w} {y} Q{x + w} {y + 6} {x + w - 6} {y + 6} H{x + 5} Q{x + 1} {y + 6} {x + 1} {y + 2} Q{x + 1} {y - 2} {x + 5} {y - 2} H{x + w - 8}', None, 3.5, f'stroke="{DGREY}"')


for n in (2, 4, 6):
    art(f'pencil_{n}_clips', S(100, 150, 86), pencil(24, 84, n * 26), *[clip(24 + i * 26, 120, 26) for i in range(n)])
art('pencil_and_ruler', S(100, 176, 84), ruler_strip(0, y=110), pencil(26, 80, 96))
art('rope_and_string', S(100, 170, 84), thing('rope_long', 100, 70, .96), P('M64 142 Q84 130 100 142 T136 142', None, 4, f'stroke="{RED}"'), C(64, 142, 5, RED, 3))
alias('snake_medium', 'snake_middle')


# ---------------------------------------------------------------- balances
def blk(n, col=Y):
    return ''.join(R(-30 + (i % 4) * 15, -15 - (i // 4) * 15, 14, 14, col, sw=3) for i in range(n))


def marbles(n):
    return ''.join(C(n1(-9 * (n - 1) + i * 18), -9, 8, '#7EC8F2', 3) for i in range(n))


DOWN_L = P('M38 150 l0 26 M30 168 l8 10 l8 -10', None, 5, f'stroke="{RED}"')
UP_R = P('M184 112 l0 -26 M176 94 l8 -10 l8 10', None, 5, f'stroke="{RED}"')
art('balance_apple_brick', balance(thing('apple', 0, -20, .24), thing('brick', 0, -16, .4), -1))
art('balance_apple_five_blocks', balance(thing('apple', 0, -22, .26), blk(5), 0))
art('balance_book_eight_blocks', balance(thing('book', 0, -18, .36), blk(8), 0))
art('balance_book_six_blocks', balance(thing('book', 0, -18, .36), blk(6), 0))
art('balance_orange_four_marbles', balance(thing('orange', 0, -22, .26), marbles(4), 0))
art('balance_scale', balance(thing('brick', 0, -16, .4), blk(2), 1), DOWN_L, UP_R)
art('balance_scale_blocks', balance(thing('shoe', 0, -18, .36), blk(7), 0))
art('scale_apple_6_blocks', balance(thing('apple', 0, -22, .26), blk(6), 0))
art('scale_ball_down', balance(thing('ball', 0, -20, .28), thing('brick', 0, -16, .4), 1))
art('scale_ball_up', balance(thing('ball', 0, -20, .28), thing('brick', 0, -16, .4), -1))
art('scale_pumpkin_and_orange', balance(thing('pumpkin', 0, -24, .38), thing('orange', 0, -20, .22), 1))
art('scale_pumpkin_orange', balance(thing('pumpkin', 0, -24, .38), thing('orange', 0, -20, .22), 1))


# ---------------------------------------------------------------- paths, time, size, number
def footprint(x, y):
    return P(f'M{x - 11} {y} Q{x - 11} {y - 6} {x - 2} {y - 6} Q{x + 11} {y - 7} {x + 12} {y} Q{x + 11} {y + 7} {x - 2} {y + 6} Q{x - 11} {y + 6} {x - 11} {y} Z', TAN, 3) + P(f'M{x + 16} {y - 5}h0M{x + 17} {y}h0M{x + 16} {y + 5}h0', None, 5)


art('path_door_to_bin_five_steps', R(8, 8, 184, 184, '#FFF1D6', rx=16), R(8, 120, 184, 72, '#E8C99A', sw=0), P('M8 120 H192', None, 4), thing('door', 34, 82, .5),
    thing('bin', 170, 134, .36), *[footprint(60 + i * 20, 150 + (i % 2) * 18) for i in range(5)], R(8, 8, 184, 184, None, rx=16))


def route(turn):
    sgn = -1 if turn == 'left' else 1
    end = 100 + sgn * 52
    bt = 'stroke-linecap="butt"'
    o = R(8, 8, 184, 184, G, rx=16) + P(f'M100 189 V84 H{end}', None, 40, bt) + P(f'M100 189 V84 H{end}', None, 30, f'stroke="{GREY}" ' + bt)
    o += P(f'M100 178 V84 H{100 + sgn * 34}', None, 5, f'stroke="{RED}" stroke-dasharray="10 8"') + arrow(100 + sgn * 20, 84, 100 + sgn * 38, 84, RED, 5)
    o += thing('house', 100 + sgn * 64, 74, .26) + tree(100 - sgn * 44, 68, .34)
    return o + R(8, 8, 184, 184, None, rx=16)


art('path_left_at_tree', route('left'))
art('path_right_at_tree', route('right'))
art('long_time', R(8, 8, 184, 184, NIGHT, rx=16), C(156, 42, 16, MOONY), dot(48, 34, 3, WHITE), dot(96, 50, 3, WHITE), thing('child_sleeping', 100, 122, .84))
art('short_time', R(8, 8, 184, 184, '#FFF1D6', rx=16), thing('sneeze_open', 100, 104, .86), R(8, 8, 184, 184, None, rx=16))
art('long_short_time_pictures', R(8, 30, 90, 140, NIGHT, rx=12), C(80, 50, 8, MOONY), thing('child_sleeping', 53, 110, .42),
    R(102, 30, 90, 140, '#FFF1D6', rx=12), thing('sneeze_open', 147, 104, .58), R(102, 30, 90, 140, None, rx=12))
art('tall', S(100, 184, 60), tree(84, 182, 1, DGREEN), arrow(170, 176, 170, 22), P('M160 182 H180 M160 16 H180', None, 5))


def tall_tree(x, base, hh, col=DGREEN):
    return R(x - 4, base - 24, 8, 24, BROWN, rx=2, sw=4) + E(x, n1(base - 24 - hh / 2), 13, n1(hh / 2), col, 4)


art('tall_trees_nine', R(8, 8, 184, 184, B, rx=16), R(8, 100, 184, 92, G, sw=0), P('M8 100 H192', None, 4),
    *[tall_tree(30 + i * 35, 100, 64) for i in range(5)], *[tall_tree(x, 178, 64) for x in (26, 76, 124, 174)],
    *[R(x - 3, 166, 6, 12, BROWN, sw=3) + E(x, 156, 15, 12, GREEN, 4) for x in (50, 100, 150)], R(8, 8, 184, 184, None, rx=16))
art('worm_under_nest', R(8, 8, 184, 184, B, rx=16), P('M16 70 Q100 85 184 61', None, 16, f'stroke="{BROWN}" stroke-linecap="butt"'), thing('nest', 100, 58, .5), R(8, 150, 184, 42, G, sw=0),
    P('M8 150 H192', None, 4), thing('worm', 100, 152, .5), R(8, 8, 184, 184, None, rx=16))
art('big_number_first', R(14, 26, 70, 56, GOLD, rx=12), text('41', 49, 66, 28), text('+ 3', 124, 66, 22),
    P('M20 150 H180', None, 5), P(''.join(f'M{40 + i * 40} 142 v16' for i in range(4)), None, 4),
    *[P(f'M{40 + i * 40} 138 Q{60 + i * 40} 106 {80 + i * 40} 138', None, 5, f'stroke="{RED}"') for i in range(3)],
    texts([('41', 40, 180), ('42', 80, 180), ('43', 120, 180), ('44', 160, 180)], 12))
