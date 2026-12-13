# Grades R-3 maths pictures, batch 10a (2026-12 maths packs): what the tutor
# holds in the "catch the tutor" scenes. Each picture shows the task itself,
# never the tutor's slip.
import math
from sk import *
from g_shapes import clock, clock_pic, shp
from t04 import sent, bars
from t05 import nline, track
from t06 import pat, sh
from t09 import tt, card2


def spots(n, cx, cy, cell, cols=None):
    """Centres of n items in a centred grid."""
    cols = cols or math.ceil(math.sqrt(n))
    rows = math.ceil(n / cols)
    out = []
    for i in range(n):
        r, c = divmod(i, cols)
        inrow = min(cols, n - r * cols)
        out.append((round(cx + (c - (inrow - 1) / 2) * cell, 1), round(cy + (r - (rows - 1) / 2) * cell, 1)))
    return out


def minis(kind, n, cx, cy, cell, r, col=None, cols=None):
    return ''.join(mini(kind, x, y, r, col) for x, y in spots(n, cx, cy, cell, cols))


def things(slug, n, cx, cy, cell, s, cols=None):
    return ''.join(thing(slug, x, y, s) for x, y in spots(n, cx, cy, cell, cols))


def gone(x, y):
    """A small arrow: this one moves away."""
    return arrow(x, y, x + 22, y - 16, RED, 4)


def xout(x, y, r):
    return P(f'M{x - r:.1f} {y - r:.1f} L{x + r:.1f} {y + r:.1f} M{x + r:.1f} {y - r:.1f} L{x - r:.1f} {y + r:.1f}', None, 5, f'stroke="{RED}"')


def sum_card(s, *below):
    """A number sentence card on top, what it counts underneath."""
    return S(100, 180, 90) + card([s], 20, 24, 160, 70, col='#FFF6D8') + ''.join(below)


def two_clocks(h1, m1, h2, m2):
    return S(144, 196, 50) + clock(h1, m1, 56, 60, 44) + clock(h2, m2, 144, 138, 44) + arrow(122, 28, 166, 64, RED, 5)


def ten_rows(full, extra, cols=(RED, BLUE)):
    """full ten frames and a frame with extra dots, stacked."""
    n = full + (1 if extra else 0)
    w = min(150, 168 / (n * .4 + (n - 1) * .06))
    hh = w * .4
    y0 = 100 - (n * hh + (n - 1) * 8) / 2
    o = S(100, round(min(192, y0 + n * (hh + 8) + 4), 1), 84)
    for i in range(n):
        o += ten_frame(10 if i < full else extra, round(100 - w / 2, 1), round(y0 + i * (hh + 8), 1), round(w, 1), cols[i % 2])
    return o


def ten_stick(x, y, hh=120, col=Y):
    """A ten stick: a column of ten joined cubes."""
    s = hh / 10
    return R(round(x - s / 2, 1), y, round(s, 1), hh, col, sw=4) + P(''.join(f'M{x - s / 2:.1f} {y + s * i:.1f} h{s:.1f}' for i in range(1, 10)), None, 3)


def hundred_sq(x, y, s=8, col=Y):
    return R(x, y, s * 10, s * 10, col, sw=4) + P(''.join(f'M{x + s * i} {y} v{s * 10}M{x} {y + s * i} h{s * 10}' for i in range(1, 10)), None, 2)


def cone(x, y, hh, col=ORANGE):
    """A traffic cone standing on (x, y)."""
    w = hh * .42
    return (R(round(x - w * .9, 1), round(y - hh * .1, 1), round(w * 1.8, 1), round(hh * .1, 1), col, rx=2, sw=4)
            + P(f'M{x - w * .7:.1f} {y - hh * .1:.1f} L{x - w * .14:.1f} {y - hh:.1f} H{x + w * .14:.1f} L{x + w * .7:.1f} {y - hh * .1:.1f} Z', col, 4)
            + P(f'M{x - w * .42:.1f} {y - hh * .5:.1f} H{x + w * .42:.1f}', None, round(hh * .1, 1), f'stroke="{WHITE}"'))


def strawline(x, y, hh, col=RED):
    return P(f'M{x} {y} V{y - hh}', None, 12) + P(f'M{x} {y} V{y - hh}', None, 6, f'stroke="{col}"')


def heart_at(x, y, r, col=RED):
    return P(f'M{x} {y + r:.1f} C{x - r * 1.6:.1f} {y - r * .2:.1f} {x - r * .8:.1f} {y - r * 1.3:.1f} {x} {y - r * .4:.1f} C{x + r * .8:.1f} {y - r * 1.3:.1f} {x + r * 1.6:.1f} {y - r * .2:.1f} {x} {y + r:.1f} Z', col, 4)


def qbox(x, y, r):
    return sh('?', x, y, r, WHITE)


def icon_pat(slugs, s=.2, y=100):
    """A row of pictures, '?' for the gap at the end."""
    n = len(slugs)
    gap = 184 / n
    o = S(100, y + 40, 90)
    for i, sl in enumerate(slugs):
        x = round(8 + gap * (i + .5), 1)
        o += qbox(x, y, min(16, gap * .38)) if sl == '?' else thing(sl, x, y, s)
    return o


def cols_of(kind, ns, col=None, r=9):
    """Columns of mini icons standing on a line, one column per count."""
    gap = 180 / len(ns)
    o = S(100, 178, 90) + P('M12 168 H188', None, 4)
    for i, n in enumerate(ns):
        x = 10 + gap * (i + .5)
        per = 2 if n > 4 else 1
        for j in range(n):
            r_, c_ = divmod(j, per)
            o += mini(kind, round(x + (c_ - (per - 1) / 2) * r * 2.4, 1), round(152 - r_ * r * 2.3, 1), r, col)
    return o


def month_page(first, days, mark, x=14, y=14, w=172, hh=172, col=BLUE):
    """A calendar page with no month name, one day ringed."""
    o = R(x, y, w, hh, WHITE, rx=8) + R(x, y, w, 30, col, rx=8) + R(x, y + 22, w, 8, col, sw=0) + P(f'M{x} {y + 30} h{w}', None, 5)
    o += C(x + 40, y + 15, 5, WHITE, 3) + C(x + w - 40, y + 15, 5, WHITE, 3)
    cw = (w - 12) / 7
    rh = (hh - 38) / -(-(first + days) // 7)
    nums = []
    for d in range(1, days + 1):
        r_, c_ = divmod(first + d - 1, 7)
        cx, cy = round(x + 6 + cw * (c_ + .5), 1), round(y + 34 + rh * (r_ + .5), 1)
        if d == mark:
            o += C(cx, cy, round(min(cw, rh) * .46, 1), '#FFE08A', 3)
        nums.append((str(d), cx, cy + 4))
    return o + texts(nums, 9, sw=2)


def orange_bag(x, y):
    """A small net bag of oranges."""
    return (P(f'M{x - 13} {y - 4} Q{x - 15} {y + 15} {x} {y + 15} Q{x + 15} {y + 15} {x + 13} {y - 4} Z', ORANGE, 3)
            + P(f'M{x - 9} {y - 4} L{x - 6} {y - 12} H{x + 6} L{x + 9} {y - 4}', None, 3))


def ntrack(nums, hl=None):
    """A short run of number tiles, '?' for the one to find."""
    parts = [str(v) for v in nums]
    cols = ['#FFE08A' if i == hl else None for i in range(len(parts))]
    return S(100, 150, 90) + tile_row(parts, y=72, hgt=62, cols=cols)


def big_num(v, col='#EAF6FF'):
    return S(100, 162, 84) + card([v], 30, 40, 140, 104, col=col, size=72)


def stone(x, y, s):
    return thing('rock', x, y, s)


def blue_car(x, y, s):
    return g(round(x - 100 * s, 1), round(y - 100 * s, 1), s, body('car').replace(RED, BLUE))


# ---- number sentences and number cards
tt('10x9', None, sent('10 x 9'))
tt('5x8_adds', None, sent('5 x 8'))
tt('890_wrong', None, sent('650 + 240'))
tt('adds_tens_wrong', None, sent('24 + 13'))
tt('adds_wrong', None, sent('53 + 24'))
tt('check_wrong', None, sent('800 - 300'))
tt('doubles_wrong', None, sent('25 + 25'))
tt('fact_family_wrong', None, sent('15 - 9'))
tt('fingers_wrong', None, sent('8 - 3'))
tt('fives_twenty_wrong', None, sent('5 + 5 + 5'))
tt('fours_wrong', None, sent('4 + 4 + 4'))
tt('times_two_wrong', None, sent('8 x 2'))
tt('two_less_wrong', None, sent('5 - 2'))
tt('one_more_t4', None, sent('895 + 10'))
tt('count_on_too_far', None, sent('1 + 4'))
tt('counts_on_wrong', None, sent('78 + 4'))
tt('double_three_wrong', None, sum_card('3 + 3', *[mini('ball', x, 140, 12, RED) for x in (30, 58, 86)], *[mini('ball', x, 140, 12, BLUE) for x in (114, 142, 170)]))
tt('four_plus_four_wrong', None, sum_card('4 + 4', *[mini('apple', x, 142, 11) for x in (24, 46, 68, 90)], *[mini('apple', x, 142, 11, GREEN) for x in (112, 134, 156, 178)]))
tt('count_back_wrong', None, sum_card('8 - 1', nline(list(range(4, 10)), hl=4, y=128)))
tt('adds_not_subtracts', None, S(100, 182, 90), peg_row(6, y=88, hh=64), card(['56 - 12'], 24, 110, 152, 66, col='#FFF6D8'))
tt('adds_tickets', None, S(100, 182, 90), thing('bus', 100, 56, .36), card(['300 - 200'], 20, 108, 160, 66, col='#FFF6D8'))
tt('bond_seven_wrong', None, S(100, 172, 90), num_sentence(['7', '=', '5', '+', None], y=58))
tt('bonds_wrong', None, S(100, 172, 90), num_sentence(['6', '+', None, '=', '15'], y=58))
tt('box_wrong', None, S(100, 172, 90), num_sentence(['3', '+', None, '=', '5'], y=58))
tt('equal_wrong', None, S(100, 172, 90), num_sentence(['10', '+', '4', '=', None], y=58))
tt('reads_19_wrong', None, big_num('19'))
tt('reads_sixteen_wrong', None, big_num('16'))
tt('digit_wrong', None, S(100, 172, 90), card(['19'], 30, 40, 140, 100, col='#FFF6D8', size=70), E(76, 92, 22, 38, None, 5, f'stroke="{RED}"'))
tt('compares_wrong', None, card2('12', '21'))
tt('greater_twenty_wrong', None, card2('19', '16'))
tt('less_wrong', None, card2('9', '6'))
tt('more_than_wrong', None, card2('13', '11'))

# ---- counting tracks and number lines
tt('after_seven_wrong', None, ntrack([6, 7, '?'], hl=2))
tt('before_after_wrong', None, ntrack(['?', 3, 4], hl=0))
tt('before_eighteen_wrong', None, ntrack(['?', 18, 19], hl=0))
tt('before_twelve_wrong', None, ntrack(['?', 12, 13], hl=0))
tt('count_twos_wrong', None, ntrack([14, 16, 18, '?'], hl=3))
tt('counts_50s_wrong', None, ntrack([400, 450, '?'], hl=2))
tt('counts_back_wrong', None, ntrack([5, 4, 3, '?', 1], hl=3))
tt('counts_wrong', None, ntrack([128, 129, '?'], hl=2))
tt('descending_wrong', None, ntrack([6, '?', '?'], hl=0))
tt('eighty_ten_wrong', None, ntrack([88, 89, '?'], hl=2))
tt('thirty_ten_wrong', None, ntrack([38, 39, '?'], hl=2))
tt('twenty_ten_wrong', None, ntrack([28, 29, '?'], hl=2))
tt('says_ninety_ten_t4', None, ntrack([898, 899, '?'], hl=2))
tt('line_order_wrong', None, ntrack([3, 1, 2]))
tt('order_ten_wrong', None, ntrack([8, 5, 6]))
tt('order_twenty_wrong', None, ntrack([19, 12, 16]))
tt('number_line_twenty_wrong', None, ntrack([14, 11, 17]))
tt('most_least_fifteen_wrong', None, ntrack([10, 15, 12]))
tt('orders_backwards', None, ntrack([400, 600, 500]))
tt('last_month_wrong', None, track(list(range(1, 12)) + ['?'], hl=11))
tt('frog_jump_wrong', None, nline(list(range(10, 17)), [(2, 4)], hl=2), thing('frog', 66, 76, .18))
tt('steps_wrong', None, nline(list(range(0, 6)), [(0, 3)]), arrow(118, 70, 86, 70, RED, 5))
tt('skips_july', None, S(100, 172, 90), tile_row(['May', 'June', ''], y=70, hgt=60))
tt('months_wrong', None, S(100, 172, 90), tile_row(['July', ''], y=70, hgt=60))
tt('after_sunday_wrong', None, S(100, 172, 90), tile_row(['Sunday', ''], y=70, hgt=60))

# ---- place value
tt('breaks_wrong', None, S(100, 160, 90), sticks_pic(6, 9))
tt('bundles_wrong', None, S(100, 160, 90), sticks_pic(5, 0))
tt('writes_thirteen_backwards', None, S(100, 160, 90), sticks_pic(1, 3))
tt('drawing_wrong', None, S(100, 176, 90), *[P(f'M{x} 40 V160', None, 8) for x in (24, 44, 64, 84)], *[dot(x, y, 7) for x, y in spots(9, 142, 100, 26, 3)])
tt('ten_stick_wrong', None, S(100, 180, 90), ten_stick(60, 40, 130), *[dot(x, y, 9) for x, y in spots(3, 132, 105, 30, 1)])
tt('frames_wrong', None, ten_rows(3, 4))
tt('ten_frames_wrong', None, ten_rows(2, 3))
tt('strips_wrong', None, S(100, 182, 90), ten_stick(30, 30, 140, BLUE), ten_stick(56, 30, 140, BLUE), *[C(x, y, 11, RED, 4) for x, y in spots(5, 136, 100, 28, 2)])
tt('tens_wrong', None, S(100, 176, 90), hundred_sq(10, 60, 8), *[ten_stick(106 + i * 12, 60, 80, BLUE) for i in range(8)])
tt('writes_1007', None, S(100, 176, 90), hundred_sq(30, 50, 9), *[C(x, y, 8, Y, 4) for x, y in spots(7, 152, 95, 20, 2)])

# ---- counting objects
tt('bees_wrong', None, S(100, 182, 90), things('bee', 4, 64, 110, 54, .22, 2), *[thing('bee', 146, y, .17) + gone(164, y - 6) for y in (50, 100, 150)])
tt('stars_wrong', None, S(100, 182, 90), minis('star', 5, 62, 110, 36, 15, cols=3), *[mini('star', 148, y, 12) + gone(164, y - 4) for y in (56, 100, 144)])
tt('dinos_wrong', None, S(100, 184, 92), things('dinosaur', 9, 70, 106, 48, .2, 3), thing('dinosaur', 162, 100, .2), arrow(150, 140, 190, 140, RED, 4))
tt('straws_wrong', None, S(100, 176, 80), *[strawline(36 + i * 32, 160, 110, [RED, BLUE, GOLD, GREEN, ROSE][i]) for i in range(5)], xout(132, 104, 14), xout(164, 104, 14))
tt('sweets_wrong', None, S(100, 176, 90), *[mini('sweet', x, y, 13, [ROSE, BLUE, GOLD][i % 3]) for i, (x, y) in enumerate(spots(6, 100, 100, 50, 3))], *[xout(x, y, 15) for x, y in spots(6, 100, 100, 50, 3)[3:]])
tt('counts_straws_wrong', None, S(100, 176, 80), *[strawline(22 + i * 31, 160, 120, [RED, BLUE, GOLD, GREEN, ROSE, ORANGE][i]) for i in range(6)])
tt('counts_bells_wrong', None, S(100, 182, 90), things('bell', 4, 100, 100, 80, .34, 2))
tt('counts_clouds_wrong', None, R(0, 0, 200, 200, '#EAF6FF', rx=16, sw=0), things('cloud', 5, 100, 100, 62, .26, 3))
tt('towels_wrong', None, S(100, 176, 90), P('M10 60 H190', None, 5), *[thing('towel', 28 + i * 48, 104, .3) for i in range(4)])
tt('guess_wrong', None, peg_row(7, hh=86))
tt('cones_wrong', None, S(100, 172, 90), *[cone(x, 140, 56) for x in (24, 58, 92)], *[cone(x, 140, 56, RED) for x in (142, 176)])
tt('dots_count_wrong', None, S(100, 172, 90), *[C(x, 100, 17, RED) for x in (26, 66, 106)], text('+', 138, 112, 34), C(172, 100, 17, BLUE))
tt('bead_count_wrong', None, S(100, 150, 90), beads([RED] * 5 + [WHITE] * 3))
tt('oranges_wrong', None, S(100, 176, 90), thing('orange', 44, 110, .3), thing('orange', 98, 110, .3), text('+', 136, 122, 34), thing('orange', 170, 110, .22))
tt('buttons_wrong', None, S(100, 176, 90), *[thing('button', x, 80, .24) for x in (34, 78, 122)], thing('button', 166, 140, .24), arrow(166, 70, 166, 108, RED, 5))
tt('shirts_wrong', None, S(100, 182, 90), P('M8 40 H192', None, 5), *[thing('shirt', 24 + i * 30, 70, .17) for i in range(4)], *[thing('shirt', 150 + i * 32, 140, .16) for i in range(2)], text('+', 112, 152, 30))
tt('socks_wrong', None, S(100, 176, 90), *[thing('sock', x + d, 100, .22) for x in (40, 100, 160) for d in (-11, 11)])
tt('owl_wings', None, pair('owl', 'owl', .46))
tt('counts_four_groups', None, S(100, 182, 92), *[C(x, y, 28, '#FFF6D8', 4) + ''.join(C(px, py, 8, RED, 3) for px, py in spots(3, x, y, 18, 3)) for x, y in ((40, 66), (100, 66), (160, 66), (70, 136), (130, 136))])
tt('counts_bags_wrong', None, S(100, 184, 92), *[orange_bag(x, y) for x, y in spots(15, 100, 104, 36, 5)])
tt('counts_notes_wrong', None, S(100, 184, 92), *[note(100, 52, 42 + i * 28, 74) for i in range(5)], note(10, 148, 70, 74), note(10, 148, 130, 74))
tt('array_adds', None, S(100, 176, 90), *[dot(x, y, 10, RED) for x, y in spots(18, 100, 100, 28, 6)])
tt('six_groups_wrong', None, S(100, 172, 90), counters([GOLD] * 6, r=14))
tt('halves_wrong', None, S(100, 176, 90), *[C(x, y, 11, RED, 4) for x, y in spots(16, 100, 100, 26, 4)])
tt('shares_wrong', None, S(100, 184, 92), *[mini('sweet', x, y, 9, [ROSE, BLUE, GOLD][i % 3]) for i, (x, y) in enumerate(spots(10, 100, 54, 34, 5))], peg('girl', 60, 184, 80), peg('sipho', 140, 184, 80))
tt('slices_unfair', None, S(100, 184, 92), *[P(f'M{x - 14} {y + 10} L{x} {y - 16} L{x + 14} {y + 10} Z', GOLD, 4) for x, y in spots(6, 100, 56, 30, 6)], E(56, 146, 40, 16, WHITE, 5), E(144, 146, 40, 16, WHITE, 5))
tt('cuts_unequal', None, S(100, 172, 80), C(100, 100, 66, '#E8C07A'), P('M100 34 V166', None, 5, 'stroke-dasharray="10 8"'), *[dot(x, y, 4, BROWN) for x, y in ((70, 70), (130, 80), (80, 130), (124, 128))])
tt('dice_wrong', None, S(100, 176, 90), thing('dice_four', 50, 90, .36), thing('dice_two', 150, 90, .36), text('+', 100, 102, 30))
tt('book_wrong', None, S(100, 176, 90), P('M100 40 Q60 26 16 40 V164 Q60 150 100 164 Q140 150 184 164 V40 Q140 26 100 40 Z M100 40 V164', WHITE), *[thing('ladybird', x, y, .14) for x, y in spots(4, 58, 100, 36, 2)], qbox(142, 100, 20))

# ---- comparing
tt('cars_equal', None, S(100, 182, 90), *[thing('car', 40 + i * 60, 64, .24) for i in range(3)], *[blue_car(40 + i * 60, 136, .24) for i in range(3)])
tt('more_blue_wrong', None, S(100, 172, 90), *[mini('block', 30 + i * 34, 70, 14, RED) for i in range(4)], *[mini('block', 30 + i * 34, 130, 14, BLUE) for i in range(3)])
tt('more_wrong', None, S(100, 172, 90), R(14, 40, 80, 120, '#FFF6D8', rx=12), *[dot(x, y, 9) for x, y in spots(6, 54, 100, 26, 2)], R(106, 40, 80, 120, '#EAF6FF', rx=12), *[dot(x, y, 9) for x, y in spots(2, 146, 100, 26, 1)])
tt('more_cups_wrong', None, S(100, 182, 90), *[mini('cup', x, y, 9) for x, y in spots(11, 100, 54, 28, 6)], *[E(x, y, 11, 5, WHITE, 3) for x, y in spots(14, 100, 140, 25, 7)])
tt('more_leaves_wrong', None, S(100, 182, 90), *[mini('leaf', x, y, 13) for x, y in spots(6, 56, 100, 36, 2)], *[stone(x, y, .17) for x, y in spots(4, 148, 100, 42, 2)])
tt('least_most_wrong', None, cols_of('cup', [7, 3, 5]))
tt('order_cups_wrong', None, cols_of('cup', [2, 5, 3]))
tt('birthday_more_wrong', None, bars([4, 2], [ROSE, BLUE], ['May', 'June']))
tt('graph_wrong', None, S(100, 178, 90), P('M30 164 H170', None, 5), *[shp('circle', 70, 140 - i * 40, 32, face=False) for i in range(3)], *[shp('square', 130, 140 - i * 40, 32, face=False) for i in range(2)])
tt('cat_taller', None, S(100, 184, 90), thing('giraffe', 66, 96, .84), thing('cat', 156, 150, .32))
tt('snail_fast_wrong', None, pair('snail', 'cheetah', .5))
tt('capacity_wrong', None, pair('bucket', 'mug', .5))
tt('bottle_more_wrong', None, S(100, 182, 92), thing('jug', 50, 76, .46), thing('bottle', 150, 76, .46), *[mini('cup', x, y, 10) for x, y in spots(5, 50, 152, 24, 3)], *[mini('cup', x, 152, 10) for x, _ in spots(3, 150, 0, 24, 3)])
tt('measure_wrong', None, S(100, 172, 90), thing('table', 52, 100, .44), thing('table', 140, 100, .44), card(['10'], 30, 136, 44, 36, col='#FFF6D8'), card(['10'], 118, 136, 44, 36, col='#FFF6D8'))
tt('measures_wrong', None, S(100, 176, 90), thing('door', 54, 96, .54), thing('window', 150, 104, .4))
tt('clouds_wrong_order', None, R(0, 0, 200, 200, '#EAF6FF', rx=16, sw=0), thing('cloud', 48, 90, .42), thing('cloud', 124, 100, .3), thing('cloud', 176, 108, .18))
tt('left_right_mixup', None, S(100, 176, 90), thing('ball', 52, 120, .5), thing('box', 142, 110, .48))

# ---- balances
tt('balance_wrong', None, balance(thing('bag', 0, -18, .2), cube_stack(2, -7, 0, 14), 1))
tt('scale_wrong', None, balance(stone(0, -16, .18), thing('feather', 0, -16, .16), 1))

# ---- time and calendars
tt('half_past_4_wrong', None, clock_pic(3, 30))
tt('quarter_wrong', None, clock_pic(3, 45))
tt('hours_wrong', None, two_clocks(2, 0, 5, 0))
tt('one_hour_wrong', None, two_clocks(1, 30, 3, 30))
tt('christmas_july', None, S(100, 190, 90), calendar('December', 1, 31, {25: '#FFE08A'}, rows=4))
tt('finds_12th', None, S(100, 190, 90), month_page(2, 30, 21))

# ---- shapes and fractions
tt('circle_sides', None, S(100, 180, 64), shp('circle', face=False))
tt('counts_sides_wrong', None, S(100, 180, 64), shp('rectangle', face=False))
tt('triangle_sides_wrong', None, S(100, 180, 64), shp('triangle', face=False))
tt('two_corners', None, S(100, 180, 64), shp('rectangle', face=False), *[C(x, y, 9, RED, 4) for x, y in ((22, 58), (178, 58), (22, 142), (178, 142))])
tt('cone_view_wrong', None, S(100, 180, 64), P('M100 56 L150 150 Q100 172 50 150 Z', ORANGE), P('M50 150 Q100 128 150 150', None, 4), E(100, 20, 18, 10, WHITE, 4), dot(100, 20, 5), arrow(100, 32, 100, 50, RED, 4))
tt('fifth_bigger', None, S(100, 176, 90), frac_rect(3, 1, 30, 36, 140, 52, BLUE, WHITE), frac_rect(5, 1, 30, 112, 140, 52, RED, WHITE))
tt('names_fraction_wrong', None, S(100, 172, 90), frac_rect(5, 2, 20, 60, 160, 80, GREEN, WHITE))
tt('names_third_wrong', None, S(100, 172, 80), frac_circle(3, 1, col=ORANGE))
tt('three_wholes', None, S(100, 172, 80), frac_circle(3, 3, col=GOLD))

# ---- patterns
tt('beads_wrong', None, pat([('c', RED), ('c', GOLD), ('c', BLUE), ('c', RED), ('c', GOLD), ('?', WHITE)]))
tt('own_pattern_wrong', None, pat([('moon', GOLD), ('star', GOLD), ('moon', GOLD), ('star', GOLD), ('moon', GOLD), ('?', WHITE)]))
tt('triangle_pattern_wrong', None, pat([('t', GREEN), ('t', GREEN), ('s', RED), ('t', GREEN), ('t', GREEN), ('?', WHITE)]))
tt('draw_pattern_wrong', None, S(100, 136, 90), *[(mini('star', 23 + i * 31, 100, 13) if i % 2 == 0 else heart_at(23 + i * 31, 100, 11)) for i in range(5)], qbox(178, 100, 13))
tt('fruit_pattern_wrong', None, icon_pat(['apple', 'banana', 'apple', 'banana', '?']))
tt('clap_stamp', None, icon_pat(['hand', 'foot', 'hand', 'foot', '?']))
tt('pegs_wrong', None, icon_pat(['peg_red', 'peg_blue', 'peg_red', 'peg_blue'], .3))

# ---- charts
tt('chart_wrong', None, chart_bars([3, 6, 4, 2], ['milk', 'milk', 'milk', 'milk']))
tt('reads_graph_wrong', None, chart_bars([5, 4, 6, 3], ['soccer_ball', 'rugby_ball', 'netball', 'cricket_bat']))

# ---- tools
tt('paintbrush_nail', None, S(100, 176, 90), R(20, 120, 160, 40, '#C98B4E', rx=4), P('M100 120 V70 M86 70 H114', None, 6), P('M100 120 V70', None, 3, f'stroke="{SILVER}"'), qbox(100, 40, 18))

# ---- pictures already drawn
tt('bird_cage', 'bird_in_cage')
tt('points_bus_bar', 'bar_graph_transport')
tt('shoes_count_wrong', 'shoes_four_pairs')
tt('sorts_wrong', 'buttons_sorted_red_blue')
tt('supper_morning_wrong', 'bedtime')
tt('teaspoon_wrong', 'teaspoon')
tt('tin_faces_wrong', 'tin')
tt('stone_lighter', 'tt_scale_wrong')
tt('noise_wrong', 'tt_clap_stamp')
tt('count_fives_wrong', 'tt_counts_fives_wrong')
tt('triangle_square_wrong', 'tt_triangle_sides_wrong')
