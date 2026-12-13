# Grades R-3 maths pictures, batch 10e (2026-12 maths packs): people,
# children by name, animals, positions, food, clothes and everyday scenes.
from sk import *
import sk
from nature import tree, cloud
from g_maths import sumcard
from g_shapes import clockface, hands_at, shp
from t05 import nline, track, grid
from t06 import pat
from numwords import words_to_int
import math

# ---- the named children: one look each, used wherever the name comes up
NAMED = {
    'anika': dict(skin=SKIN3, shirt='#2BA6A0', pants=G, hairstyle='long', haircol=BROWN, skirt=True),
    'ayanda': dict(skin=SKIN2, shirt=GOLD, pants=Y, hairstyle='bun', skirt=True),
    'kagiso': dict(skin=SKIN2, shirt=RED, pants=NIGHT, hairstyle='short'),
    'lerato': dict(skin=SKIN1, shirt=PURPLE, pants=PU, hairstyle='puffs', skirt=True),
    'mandla': dict(skin=SKIN2, shirt=BLUE, pants=NIGHT, hairstyle='cap', haircol=GOLD),
    'naledi': dict(skin=SKIN1, shirt=ROSE, pants=PK, hairstyle='bun', skirt=True),
    'pieter': dict(skin=SKIN3, shirt=GREEN, pants=BLUE, hairstyle='short', haircol='#C98B4E'),
    'thabo': dict(skin=SKIN1, shirt=ORANGE, pants=NIGHT, hairstyle='short'),
    'zanele': dict(skin=SKIN2, shirt='#2E8B57', pants=G, hairstyle='puffs', skirt=True),
}
for _k, _v in NAMED.items():
    sk.CH[_k] = _v
    sk.KIDS.add(_k)
ALLKIDS = ['kagiso', 'zanele', 'thabo', 'lerato', 'mandla', 'anika', 'pieter', 'naledi', 'ayanda', 'sipho']


def nametag(name, x=100, y=152, w=124):
    sz = fit(name, w - 24, 26)
    return R(x - w / 2, y, w, 38, WHITE, rx=10) + text(name, x, y + 19 + sz * .36, sz)


for _n in ALLKIDS:
    art('child_' + _n, S(100, 186, 50), who_(_n, 100, 186, 1.02))
for _n in ('anika', 'kagiso', 'lerato'):
    art(_n, S(100, 146, 46), who_(_n, 100, 146, .78), nametag(_n.capitalize()))


# ---- number cards, bonds and quick facts
for _e in ('16 + 3', '17 + 2', '17 + 3', '18 + 2', '19 + 1', '20 + 0'):
    art(_e, sumcard(_e))
for _sl in ('eleven, fourteen, seventeen', 'fifteen, twelve, ten', 'fifty, thirty-five, twenty', 'five, six, eight',
            'five, three, two', 'forty-nine, fifty-two, sixty', 'four hundred, five hundred, six hundred'):
    art(_sl, S(100, 150, 84), tile_row([str(words_to_int(p.strip().replace('-', ' '))) for p in _sl.split(',')], y=70, hgt=60))


def bond(whole, a, b):
    o = S(100, 186, 80) + P('M100 62 L50 140 M100 62 L150 140', None, 6)
    o += C(100, 52, 36, Y) + C(50, 146, 32, B) + C(150, 146, 32, G)
    return o + texts([(str(whole), 100, 63), (str(a), 50, 156), (str(b), 150, 156)], 28)


art('bond_13_7_20', bond(20, 13, 7))
art('bond_22_8_30', bond(30, 22, 8))
art('bond_9_6_15', bond(15, 9, 6))


def facts(lines, pic=None):
    n = len(lines)
    y0 = 96 if pic else 30
    hh = (184 - y0) / n
    o = S(100, 188, 90) + (pic or '')
    for i, l in enumerate(lines):
        o += R(14, y0 + i * hh, 172, hh - 10, '#FFF6D8' if i % 2 == 0 else '#EAF6FF', rx=10)
        sz = fit(l, 148, min(30, (hh - 10) * .46))
        o += text(l, 100, y0 + i * hh + (hh - 10) / 2 + sz * .36, sz)
    return o


art('break_down_123_250', facts(['123 = 100 + 20 + 3', '250 = 200 + 50']))
art('facts_3_4_tens', facts(['3 + 4 = 7', '30 + 40 = 70']))
art('facts_to_30', facts(['22 + 8 = 30', '30 - 8 = 22']))
art('fives_and_twos', facts(['5 x 6 = 30', '2 x 6 = 12']))
art('cheetah_quick_facts', facts(['4 + 3 = 7', '9 - 2 = 7'], thing('cheetah', 100, 46, .5)))
for _v in (10, 20, 25, 50):
    art(f'is_{_v}', S(100, 166, 80), R(24, 52, 152, 96, '#EEFBEA', rx=14), text(f'= {_v}', 100, 116, fit(f'= {_v}', 116, 50)))
art('eight rand', S(100, 150, 84), coins_row(['r5', 'r2', 'r1'], 104, 30))
art('four tens', S(100, 160, 80), sticks_pic(4, 0, 100, 100))
art('four eighths', S(100, 182, 70), frac_circle(8, 4, 100, 100, 72, ORANGE, '#FFF1D6'))
art('count on', nline([3, 4, 5, 6, 7], jumps=[(1, 2)], hl=2))
art('half an hour', S(100, 190, 56), clockface(100, 104, 72, nums=False), P('M100 104 L100 32 A72 72 0 0 1 100 176 Z', '#FFE08A', 0),
    *[text(str(n), 100 + 44 * math.cos(math.radians(n * 30 - 90)), 104 + 44 * math.sin(math.radians(n * 30 - 90)) + 7, 14) for n in (12, 3, 6, 9)],
    hands_at(100, 104, 72, 2, 30))
art('july', calendar('July', 2, 31))


# ---- place value: where is the five
def pv(num, hi):
    o = S(100, 176, 84)
    for i, (c, d) in enumerate(zip('HTO', str(num))):
        x = 22 + i * 54
        o += R(x, 40, 48, 34, '#DDEBFF', rx=6) + R(x, 80, 48, 80, '#FFE08A' if i == hi else WHITE, rx=6)
        o += text(c, x + 24, 66, 18) + text(d, x + 24, 138, 36)
    return o


art('five_ones', pv(605, 2))
art('five_tens', pv(352, 1))


# ---- sticks and bundles
def hundred(cx, cy, hh=70):
    o = R(cx - 22, cy - hh / 2, 44, hh, TAN, rx=6) + P(''.join(f'M{cx + i * 6:.0f} {cy - hh / 2 + 4:.0f}V{cy + hh / 2 - 4:.0f}' for i in range(-3, 4)), None, 2, 'opacity=".4"')
    return o + R(cx - 25, cy - hh / 4 - 5, 50, 10, BLUE, rx=3, sw=4) + R(cx - 25, cy + hh / 4 - 5, 50, 10, BLUE, rx=3, sw=4)


def hund_tens(h, t, o=0, y=100, hh=74):
    w = h * 52 + (12 if h and t else 0) + t * 30 + (12 if (h or t) and o else 0) + o * 12
    k = min(1, 180 / w)
    x = 100 - w * k / 2
    out = ''
    for i in range(h):
        out += g(x + 26 * k, y, k, hundred(0, 0, hh)); x += 52 * k
    x += (12 * k if h and t else 0)
    for i in range(t):
        out += g(x + 15 * k, y, k, bundle(0, 0, hh * .8)); x += 30 * k
    x += (12 * k if (h or t) and o else 0)
    for i in range(o):
        out += stick(x + 6 * k, y - hh * .4 * k, y + hh * .4 * k); x += 12 * k
    return out


art('bundle_ten_four_sticks', S(100, 160, 80), sticks_pic(1, 4, 100, 90))
art('bundles_2_hundreds_3_tens', S(100, 160, 90), hund_tens(2, 3))
art('bundles_8_hundreds_5_tens', S(100, 178, 92), *[g(14 + (i % 4) * 30, 32 + (i // 4) * 76, .6, hundred(22, 50, 96)) for i in range(8)],
    *[g(140 + (i % 3) * 18, 34 + (i // 3) * 76, .66, bundle(13, 46, 90)) for i in range(5)])
art('bundles_hundreds_tens', S(100, 160, 90), hund_tens(1, 2, 3))
art('bundles_of_ten', S(100, 170, 90), sticks_pic(3, 0, 120, 80), *[P(f'M{a} 70 Q{a + 17} 40 {a + 34} 70', None, 4, f'stroke="{RED}"') for a in (66, 100)], arrow(124, 64, 134, 70, RED, 4))


# ---- big, medium and small; long and short
def bowl(cx, by, w, col=BLUE):
    hh = w * .46
    return P(f'M{cx - w / 2:.0f} {by - hh:.0f} L{cx + w / 2:.0f} {by - hh:.0f} Q{cx + w * .44:.0f} {by} {cx} {by} Q{cx - w * .44:.0f} {by} {cx - w / 2:.0f} {by - hh:.0f} Z', col) + E(cx, round(by - hh), round(w / 2), round(w * .09), '#DDEBFF', 4)


art('bowl_big', S(100, 176, 80), bowl(100, 172, 170))
art('bowl_medium', S(100, 176, 58), bowl(100, 172, 116))
art('bowl_small', S(100, 176, 36), bowl(100, 172, 64))


def belt(n):
    x = 100 - n / 2
    return S(100, 132, n / 2 + 10) + R(x + 16, 92, n - 16, 26, BROWN, rx=6) + P(''.join(f'M{x + 40 + i * 18:.0f} 105h0' for i in range(int((n - 50) / 18) + 1)), None, 6, f'stroke="{TAN}"') + R(x, 86, 28, 38, None, rx=5, sw=7, extra=f'stroke="{GOLD}"') + R(x, 86, 28, 38, None, rx=5, sw=2)


art('belt_long', belt(176))
art('belt_medium', belt(116))
art('belt_short', belt(62))


def dress(hem, col=ROSE):
    k = (hem - 70) / 104
    return S(100, hem + 8, 40 + 36 * k) + P(f'M76 24 L124 24 L130 70 L{130 + 40 * k:.0f} {hem} L{70 - 40 * k:.0f} {hem} L70 70 Z', col) + P('M76 24 Q100 44 124 24 M70 70 h60', None, 5)


art('dress_long', dress(176))
art('dress_short', dress(112))
art('boot_big', S(100, 182, 56), thing('boot', 100, 104, .92))
art('boot_small', S(100, 182, 28), thing('boot', 100, 144, .42))
art('chair_big', S(100, 182, 60), chair(100, 180, 1.5))
art('chair_small', S(100, 182, 30), chair(100, 180, .7))
art('dog_big', S(100, 182, 70), thing('dog', 100, 100, .95))
art('cat_small', S(100, 182, 30), thing('cat', 100, 148, .38))
art('bears_big_small', S(100, 180, 92), thing('bear', 70, 98, .72), thing('bear', 158, 140, .34))
art('elephant_and_ant', S(100, 180, 92), thing('elephant', 76, 100, .78), thing('ant', 166, 164, .2))
art('giraffe_and_dog', S(100, 184, 92), thing('giraffe', 72, 98, .92), thing('dog', 152, 154, .32))
art('giraffe_and_zebra', S(100, 184, 92), thing('giraffe', 64, 96, .92), thing('zebra', 144, 130, .56))
art('giraffe_zebra', S(100, 186, 92), thing('giraffe', 50, 64, .56), thing('zebra', 150, 82, .34), thing('snake_long', 58, 156, .5), thing('worm_short', 156, 160, .4))
art('ant_short', S(100, 150, 40), thing('ant', 100, 110, .5))
art('bush_short', S(100, 172, 70), P('M30 170 Q20 120 60 112 Q70 84 100 92 Q134 82 142 112 Q182 118 170 170 Z', GREEN), P('M64 150 q10 -12 20 0 M110 140 q10 -12 20 0', None, 4, f'stroke="{DGREEN}"'))
art('crayon_short', S(100, 132, 46), crayon(100, 112, RED, rot=90, s=1.5))
art('eraser_short', S(100, 150, 46), thing('eraser', 100, 110, .6))


def wall_door(w):
    return R(0, 0, 200, 176, '#FFF1D6', sw=0) + R(0, 176, 200, 24, '#E8C99A', sw=0) + P('M0 176 H200', None, 4) + R(100 - w / 2 - 8, 42, w + 16, 136, WHITE, rx=4) + door(100 - w / 2, 50, w, 126)


art('door_narrow', wall_door(46))
art('door_wide', wall_door(124))

# ---- where is it? cats, dogs, the bus
art('cat_on_top_box', rel('cat', 'box', 'on', .36, .6))
art('cat_behind_box', rel('cat', 'box', 'behind', .36, .6))
art('cat_left_box', rel('cat', 'box', 'left', .36, .6))
art('cat_right_box', rel('cat', 'box', 'right', .36, .6))
art('cat_box_ball_dog', S(100, 186, 90), thing('ball', 126, 84, .22), thing('box', 90, 114, .6), thing('cat', 90, 52, .36), thing('dog', 168, 146, .34))
art('cat_dog_ball_box', S(100, 186, 90), thing('dog', 126, 70, .34), thing('box', 100, 108, .6), thing('cat', 96, 156, .32), thing('ball', 30, 160, .2))


def open_box(x, y, w, hh):
    return (P(f'M{x} {y} L{x - 14} {y - 20} L{x + w * .4:.0f} {y - 20} L{x + w * .5:.0f} {y} Z', '#C98B4E') + P(f'M{x + w} {y} L{x + w + 14} {y - 20} L{x + w * .6:.0f} {y - 20} L{x + w * .5:.0f} {y} Z', '#C98B4E')
            + R(x, y, w, hh, '#D9A066') + P(f'M{x + w / 2} {y + 6} V{y + hh - 6}', None, 3, 'opacity=".4"'))


art('cat_dog_box', S(100, 186, 90), thing('cat', 76, 84, .4), open_box(30, 112, 92, 66), thing('dog', 164, 136, .38))
art('cat_in_front_bus', S(100, 186, 90), thing('bus', 100, 96, .8), thing('cat', 100, 152, .3))
art('dog_in_front_bus', S(100, 186, 90), thing('bus', 100, 96, .8), thing('dog', 100, 150, .32))
art('bike_behind_bus', S(100, 186, 90), thing('bike', 150, 96, .48), thing('bus', 86, 128, .8))
art('car_behind_bus', S(100, 186, 90), thing('car', 148, 98, .5), thing('bus', 86, 128, .8))


def plate_big(food_under='', food_on=''):
    return S(100, 160, 80) + food_under + E(100, 128, 82, 30, WHITE, 5) + E(100, 126, 56, 18, None, 3, f'stroke="{GREY}"') + food_on


art('banana_on_plate', plate_big(food_on=thing('banana', 100, 104, .52)))
art('banana_under_plate', plate_big(food_under=thing('banana', 100, 152, .6)))
art('carrot_on_plate', plate_big(food_on=thing('carrot', 100, 104, .5)))
art('book_on_chair', S(100, 182, 60), chair(100, 180, 1.4), book(100, 104, 50, BLUE))
art('book_under_chair', S(100, 182, 60), chair(100, 180, 1.4), book(98, 158, 42, BLUE))
art('bread_on_table', S(100, 184, 80), thing('table', 100, 118, .9), thing('bread', 100, 64, .36))
art('bread_in_lunch_box', S(100, 182, 80), P('M30 96 L48 40 L152 40 L170 96 Z', '#7EA8F2'), R(30, 96, 140, 70, BLUE, rx=10),
    P('M60 112 Q60 86 84 86 Q108 86 108 112 Z M96 112 Q96 86 120 86 Q144 86 144 112 Z', '#F4D19B', 4), R(30, 108, 140, 58, BLUE, rx=10))
art('chick_on_egg', S(100, 182, 56), thing('egg', 100, 130, .5), thing('chick', 100, 58, .36))
art('chick_next_to_egg', S(100, 182, 84), thing('egg', 70, 124, .56), thing('chick', 154, 136, .4))

BR = '#9C6B3C'


def branch(y=110, rev=False):
    d = f'M0 {y + 10} Q100 {y - 6} 190 {y - 4}' if not rev else f'M200 {y + 10} Q100 {y - 6} 10 {y - 4}'
    return P(d, None, 20) + P(d, None, 10, f'stroke="{BR}"') + P(f'M120 {y - 4} q10 -18 30 -22', None, 6, f'stroke="{BR}"') + thing('leaf', 154, y - 28, .14)


def nest_at(x, y, s=1, inside=''):
    return inside + g(x, y, s, P('M-40 -4 Q-38 26 0 26 Q38 26 40 -4 Z', '#B5793E'), P('M-34 6 Q0 16 34 6 M-28 16 Q0 24 28 16', None, 3, 'opacity=".5"'))


art('bird_on_branch', R(10, 10, 180, 180, B, rx=22), branch(130), thing('bird', 96, 88, .4))
art('bird_under_branch', R(10, 10, 180, 180, B, rx=22), branch(70), thing('bird', 96, 134, .4))
art('bird_in_nest', R(10, 10, 180, 180, B, rx=22), branch(140), nest_at(96, 120, 1.3, thing('bird', 96, 90, .4)))
art('bird_next_to_nest', R(10, 10, 180, 180, B, rx=22), branch(140), nest_at(66, 122, 1.2), thing('bird', 150, 96, .36))
art('bird_nest_tree', sky(), tree(100, 190, 1.15), nest_at(78, 82, .9, thing('bird', 78, 56, .28)), E(150, 168, 8, 10, CREAM, 4), thing('bird', 34, 150, .2))
art('bird_up_tree', sky(), tree(100, 190, 1.15), thing('bird', 112, 34, .22))
art('bird_down_ground', sky(), tree(100, 190, 1.15), thing('bird', 156, 168, .22))
art('birds_three_on_wire', sky(B, B, 200), P('M20 30 V190 M180 30 V190', None, 10, f'stroke="{BR}"'), P('M20 76 Q100 96 180 76', None, 4),
    *[thing('bird', x, 80 + (6 if x == 100 else 2) - 18, .2) for x in (58, 100, 142)])
def flyer(x, y, s=1, col=BLUE):
    return g(x, y, s, P('M-22 2 Q-12 -16 0 2 Q12 -16 22 2', None, 9), P('M-22 2 Q-12 -16 0 2 Q12 -16 22 2', None, 5, f'stroke="{col}"'), E(0, 4, 6, 5, col, 3))


art('birds_up_seven', sky(), cloud(140, 36, .6), tree(26, 190, .6), *[flyer(x, y) for x, y in ((50, 50), (96, 32), (136, 76), (78, 100), (116, 126), (164, 116), (150, 162))])
art('child_behind_dino', S(100, 186, 90), who_('zola', 146, 150, .7), thing('dinosaur', 86, 112, .86))
art('child_in_front_of_dino', S(100, 186, 90), thing('dinosaur', 112, 96, .86), who_('zola', 84, 186, .72))
art('child_next_to_table', S(100, 186, 92), thing('table', 74, 124, .7), who_('boy', 166, 186, .72))
art('child_under_table', S(100, 186, 92), who_('boy', 100, 182, .62, legs='sit'), thing('table', 100, 120, .9))
art('child_hands_up', S(100, 186, 60), who_('girl', 100, 186, .96, arms='up'))
art('child_hands_down', S(100, 186, 60), who_('girl', 100, 186, .96))


# ---- arrows and directions
UP = 'M100 170 L100 40 M60 80 L100 40 L140 80'


def big_arrow(col, rot=0, d=UP):
    return S(100, 186, 50) + g(100, 100, 1, P(d, None, 26, f'transform="translate(-100 -100)"'), P(d, None, 14, f'stroke="{col}" transform="translate(-100 -100)"'), rot=rot)


art('arrow_down', big_arrow(GREEN, 180))
art('arrow_forward', big_arrow(BLUE))
art('arrow_back', big_arrow(ORANGE, 0, 'M140 170 L140 80 Q140 40 100 40 Q60 40 60 80 L60 160 M30 130 L60 160 L90 130'))


def footprint(x, y, s=1, rot=0, col=BROWN):
    return g(x, y, s, P('M-12 -14 Q-14 -34 0 -36 Q14 -34 12 -14 Q10 4 8 22 Q0 32 -8 22 Q-10 4 -12 -14 Z', col, 4),
             C(-12, -44, 4, col, 3), C(-4, -48, 4, col, 3), C(5, -48, 4, col, 3), C(13, -43, 4, col, 3), rot=rot)


art('back', S(100, 186, 70), footprint(64, 74, .9), footprint(104, 130, .9), P('M162 50 V150 M140 126 L162 150 L184 126', None, 20), P('M162 50 V150 M140 126 L162 150 L184 126', None, 10, f'stroke="{RED}"'))
art('back wall', R(0, 0, 200, 150, '#FFF1D6', sw=0), R(0, 150, 200, 50, '#E8C99A', sw=0), P('M0 150 H200', None, 4),
    R(24, 28, 52, 40, '#BEE3F8'), R(124, 24, 50, 60, '#FFE08A'), P('M136 40 h26 M136 54 h26 M136 68 h18', None, 4),
    C(50, 48, 10, Y, 3), who_('pieter', 100, 192, .82, back=True))
alias('behind', 'child_behind_bus')
alias('in_front', 'child_front_bus')


# ---- number strips and buildings
def strip(nums, up=True):
    o = S(100, 180, 88)
    for i, n in enumerate(nums):
        hh = 40 + (i if up else len(nums) - 1 - i) * 26
        x = 22 + i * 40
        o += R(x, 170 - hh, 34, hh, [Y, G, B, PK][i % 4], rx=5) + text(str(n), x + 17, 162, 16)
    return o


art('ascending', strip([12, 15, 18, 21]))
art('descending', strip([21, 18, 15, 12], False))


def num_sign(n, x, y, w=60, col=WHITE):
    return R(x - w / 2, y - 14, w, 28, col, rx=6) + text(str(n), x, y + 8, 18)


def bus_no(n):
    return S(100, 180, 86) + thing('bus', 100, 104, .86) + num_sign(n, 100, 40, 70, Y)


for _n in (109, 119, 190, 260, 602, 620):
    art(f'bus_{_n}', bus_no(_n))


def house_no(n, kind='house'):
    return S(100, 184, 86) + thing(kind, 100, 110, .86) + num_sign(n, 100, 30, 64)


for _n in (105, 150, 199, 510, 909, 990):
    art(f'house_{_n}', house_no(_n))
for _n in (106, 116, 160):
    art(f'gate_{_n}', S(100, 182, 86), thing('gate', 100, 116, .82), num_sign(_n, 100, 34, 64))
art('building_shop', S(100, 186, 90), thing('shop', 100, 104, .96))
art('building_bakery', S(100, 186, 90), thing('shop', 100, 104, .96), R(68, 38, 64, 26, '#F4D19B', rx=6), P('M80 56 Q80 42 92 42 L108 42 Q120 42 120 56 Z', '#D9A066', 3), P('M92 46 v8 M100 46 v8 M108 46 v8', None, 3))
art('brick_wall', R(10, 20, 180, 160, '#B5563A', rx=4, sw=0), P(''.join(f'M10 {20 + r * 32} H190 ' for r in range(1, 5)) + ''.join(f'M{10 + (c * 45 + (22 if r % 2 else 0)) % 180} {20 + r * 32} v32 ' for r in range(5) for c in range(4)), None, 5, f'stroke="{CREAM}"'), R(10, 20, 180, 160, None, rx=4))


# ---- baskets, buttons, beans, cones, cars, chairs
def basket(n, x=100, y=150, w=150):
    o = ''
    eg = [(x - 33 + (i % 4) * 22 + (11 * (4 - n) if n < 4 else 0), y - 60) for i in range(n)]
    o += P(f'M{x - w * .42:.0f} {y - 50} Q{x} {y - 150} {x + w * .42:.0f} {y - 50}', None, 12) + P(f'M{x - w * .42:.0f} {y - 50} Q{x} {y - 150} {x + w * .42:.0f} {y - 50}', None, 6, f'stroke="{TAN}"')
    o += ''.join(E(ex, ey, 11, 14, CREAM, 3.5) for ex, ey in eg)
    o += P(f'M{x - w / 2} {y - 46} L{x + w / 2} {y - 46} L{x + w * .4:.0f} {y} L{x - w * .4:.0f} {y} Z', '#C98B4E')
    return o + P(f'M{x - w * .46:.0f} {y - 30} H{x + w * .46:.0f} M{x - w * .43:.0f} {y - 14} H{x + w * .43:.0f}', None, 3, 'opacity=".4"')


for _n in (1, 3, 4):
    art(f'basket_eggs_{_n}', S(100, 176, 76), basket(_n, 100, 172))


def btn(x, y, r=18, col=PK):
    return C(x, y, r, col, 4) + P(f'M{x - r * .25:.0f} {y - r * .25:.0f}h0M{x + r * .25:.0f} {y - r * .25:.0f}h0M{x - r * .25:.0f} {y + r * .25:.0f}h0M{x + r * .25:.0f} {y + r * .25:.0f}h0', None, max(3, r * .2))


art('buttons_1', S(100, 150, 40), btn(100, 100, 34))
art('buttons_2', S(100, 150, 70), btn(66, 100, 30), btn(134, 100, 30, BLUE))
art('buttons_3', S(100, 150, 84), btn(44, 100, 26), btn(100, 100, 26, BLUE), btn(156, 100, 26, Y))
art('buttons_one_plus_three', S(100, 150, 90), btn(24, 100, 18), text('+', 56, 112, 28), *[btn(x, 100, 18, BLUE) for x in (92, 134, 176)])


def bean_dot(x, y, r=6):
    return E(x, y, r * 1.4, r, '#B5793E', 2.5)


def bean_pile(n, cx, cy, cols=5, d=15):
    rows = -(-n // cols)
    return ''.join(bean_dot(cx + ((i % cols) - (min(cols, n - (i // cols) * cols) - 1) / 2) * d, cy + (i // cols - (rows - 1) / 2) * 13) for i in range(n))


art('bean_groups_fifteen_ten_five', S(100, 172, 92), R(6, 48, 84, 74, WHITE, rx=10), bean_pile(15, 48, 85), R(96, 56, 56, 64, WHITE, rx=10), bean_pile(10, 124, 88, 3),
    R(158, 64, 36, 56, WHITE, rx=10), bean_pile(5, 176, 92, 2), text('15', 48, 150, 18), text('10', 124, 150, 18), text('5', 176, 150, 18))
art('bean', S(100, 150, 70), P('M30 120 Q26 104 44 104 Q60 92 80 102 Q100 90 120 100 Q140 88 160 96 Q178 92 176 76 Q192 86 184 104 Q168 128 140 122 Q120 132 100 124 Q80 134 60 124 Q40 134 30 120 Z', GREEN), P('M160 96 q12 -14 16 -20', None, 4))


def cone(x, y, s=1):
    return g(x, y, s, P('M-24 30 L-6 -34 L6 -34 L24 30 Z', '#F7931E'), P('M-15 -2 L15 -2 L19 12 L-19 12 Z', WHITE, 3), R(-34, 28, 68, 12, '#F7931E', rx=3))


art('cones_two_three', S(100, 170, 94), *[cone(x, 128, .5) for x in (24, 60, 112, 146, 180)], P('M86 80 V160', None, 4, 'stroke-dasharray="8 8"'))


def mcar(x, y, s=1, col=RED):
    return g(x, y, s, P('M-30 4 L-22 -12 Q-18 -18 -8 -18 L10 -18 Q18 -18 22 -10 L30 4 Z', col), R(-36, 2, 72, 16, col, rx=6), C(-20, 18, 8, INK, 0), C(20, 18, 8, INK, 0), P('M-14 -6 h10 M4 -6 h10', None, 6, f'stroke="{SKY}"'))


def cars_in(n, box, s, col):
    x0, y0, w, hh = box
    cols = 2 if n > 1 else 1
    o = R(x0, y0, w, hh, WHITE, rx=10)
    rows = -(-n // cols)
    for i in range(n):
        r_, c_ = divmod(i, cols)
        inr = min(cols, n - r_ * cols)
        o += mcar(x0 + w / 2 + (c_ - (inr - 1) / 2) * 32 * s / .5, y0 + hh / 2 + (r_ - (rows - 1) / 2) * 30 * s / .5, s, col)
    return o


art('car_groups_five_three_one', S(100, 178, 92), cars_in(5, (6, 26, 76, 140), .42, RED), cars_in(3, (88, 50, 70, 100), .42, BLUE), cars_in(1, (160, 76, 38, 52), .36, GREEN))
art('cars_6_circled_3', S(100, 176, 90), E(52, 104, 50, 72, Y, 0, 'opacity=".6"'), E(52, 104, 50, 72, None, 5, f'stroke="{RED}"'),
    *[mcar(52 if i < 3 else 148, 50 + (i % 3) * 54, .66, [RED, BLUE, GREEN][i % 3]) for i in range(6)])


def car_top(x, y, col):
    return ''.join(R(x + dx, y + dy, 9, 20, INK, rx=3, sw=0) for dx in (-18, 31) for dy in (-34, 14)) + R(x - 10, y - 42, 42, 84, col, rx=12) + R(x - 3, y - 22, 28, 20, SKY, rx=4, sw=3)


art('cars_three_wheels', S(100, 170, 90), car_top(26, 100, RED), car_top(86, 100, BLUE), car_top(146, 100, GREEN))
def fchair(x, y, s=1, col=BLUE):
    return g(x, y, s, P('M-14 -2 V26 M14 -2 V26', None, 6), R(-14, -40, 28, 24, col, rx=4), R(-18, -14, 36, 10, col, rx=3))


art('chairs_4_rows_of_5', *[fchair(28 + c * 36, 36 + r * 44, .6, [RED, BLUE, GREEN, ORANGE][r]) for r in range(4) for c in range(5)])
art('children_chairs_six', S(100, 184, 94), *[peg(n, 22 + i * 31, 116, 72) for i, n in enumerate(['kagiso', 'zanele', 'thabo', 'lerato', 'mandla', 'anika'])], *[fchair(22 + i * 31, 158, .8, BLUE) for i in range(6)])


# ---- small helpers for the rest
alias('a box', 'box')
alias('a solid object', 'box_ball_cylinder')
alias('ask a grown-up', 'ask_adult')
alias('bathtub', 'bath')
for _a, _b in (('2', 'two'), ('4', 'four'), ('5', 'five')):
    alias('dice_' + _a, 'dice_' + _b)


def brick(x, y, w, hh=30, col='#D9663F'):
    return R(x, y, w, hh, col, rx=3) + P(f'M{x + 6} {y + 7} h{w - 12:.0f}', None, 3, f'stroke="{CREAM}" opacity=".5"')


art('a long brick', S(100, 140, 90), brick(14, 92, 172, 40))


def balloons(cx, cy, hx, hy, cols, r=17):
    o = ''
    n = len(cols)
    for i, c in enumerate(cols):
        bx, by = cx + (i - (n - 1) / 2) * r * 1.9, cy + (abs(i - (n - 1) / 2) * 8)
        o += P(f'M{hx} {hy} Q{(hx + bx) / 2 + 6:.0f} {(hy + by) / 2:.0f} {bx:.0f} {by + r * 1.2:.0f}', None, 2.5)
    for i, c in enumerate(cols):
        bx, by = cx + (i - (n - 1) / 2) * r * 1.9, cy + (abs(i - (n - 1) / 2) * 8)
        o += E(bx, by, r, r * 1.2, c, 4) + P(f'M{bx - 4:.0f} {by + r * 1.2 + 6:.0f} l4 -6 l4 6 Z', c, 3)
    return o


_hx, _hy = hand_pos('anika', 70, 186, .8, 'up', 'r')
art('anika_balloons_4', S(80, 186, 50), balloons(124, 50, _hx, _hy, [RED, BLUE, Y, GREEN]), who_('anika', 70, 186, .8, arms='up'))
art('add_more', S(100, 170, 92), *[apple(x, 100, 16) for x in (20, 52, 84)], text('+', 113, 112, 26), apple(144, 100, 16, GREEN), apple(178, 100, 16, GREEN), P('M40 140 Q100 176 160 140', None, 5), P('M148 132 L160 140 L150 152', None, 5))
def pet(kind, x, y, r=13):
    if kind == 'cat':
        return P(f'M{x - r} {y - r * .4:.0f} L{x - r * .8:.0f} {y - r * 1.4:.0f} L{x - r * .2:.0f} {y - r * .9:.0f} Z M{x + r} {y - r * .4:.0f} L{x + r * .8:.0f} {y - r * 1.4:.0f} L{x + r * .2:.0f} {y - r * .9:.0f} Z', ORANGE, 3) + C(x, y, r, ORANGE, 3) + P(f'M{x - 4} {y - 2}h0M{x + 4} {y - 2}h0M{x - 4} {y + 5}Q{x} {y + 8} {x + 4} {y + 5}', None, 3)
    return C(x, y, r, TAN, 3) + E(x - r, y - 1, r * .35, r * .75, BROWN, 3) + E(x + r, y - 1, r * .35, r * .75, BROWN, 3) + P(f'M{x - 4} {y - 3}h0M{x + 4} {y - 3}h0', None, 3) + E(x, y + 4, 3, 2.5, INK, 0)


def kidface(n, x, y, r):
    d = CH[n]
    hc = d.get('haircol', HAIR)
    o = C(x, y, r, d['skin'], 2.5) + P(f'M{x - r} {y - 1}Q{x - r} {y - r * 1.4:.0f} {x} {y - r * 1.3:.0f}Q{x + r} {y - r * 1.4:.0f} {x + r} {y - 1}Q{x} {y - r * .6:.0f} {x - r} {y - 1}Z', hc, 2.5)
    return o + P(f'M{x - r * .35:.1f} {y + 1}h0M{x + r * .35:.1f} {y + 1}h0', None, 3)


art('animals_pattern', S(100, 150, 94), *[pet(a, 20 + i * 32, 104, 11) for i, a in enumerate(['cat', 'dog'] * 3)])
art('animals_mixed', S(100, 150, 94), *[pet(a, 20 + i * 32, 104, 11) for i, a in enumerate(['cat', 'dog', 'dog', 'cat', 'cat', 'dog'])])
art('banana_bunch', S(100, 176, 70), g(100, 104, 1, thing('banana', -26, 6, .5), thing('banana', 0, -8, .5), thing('banana', 24, 8, .5)))


def scale_dial(cx, cy, r, ang=40):
    return C(cx, cy, r, WHITE, 4) + P(''.join(f'M{cx + r * .78 * math.cos(math.radians(a)):.0f} {cy + r * .78 * math.sin(math.radians(a)):.0f} L{cx + r * .92 * math.cos(math.radians(a)):.0f} {cy + r * .92 * math.sin(math.radians(a)):.0f}' for a in range(-180, 1, 30)), None, 3) + P(f'M{cx} {cy} L{cx + r * .7 * math.cos(math.radians(-90 + ang)):.0f} {cy + r * .7 * math.sin(math.radians(-90 + ang)):.0f}', None, 4, f'stroke="{RED}"')


art('bathroom_scale', S(100, 176, 80), R(26, 50, 148, 124, '#DDE3EE', rx=22), scale_dial(100, 92, 30), R(44, 126, 44, 34, GREY, rx=8, sw=3), R(112, 126, 44, 34, GREY, rx=8, sw=3))


def bead_ring(cx, cy, rx, ry, n, cols, r=7):
    return ''.join(C(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)), r, cols[i % len(cols)], 3) for i, a in enumerate(range(0, 360, 360 // n)))


art('beadwork_necklace', S(100, 182, 60), bead_ring(100, 84, 62, 64, 30, [RED, WHITE, BLUE, Y, GREEN]), P('M78 142 L100 182 L122 142 Z', RED, 4), P('M89 150 L111 150 L100 170 Z', Y, 3))


def tri(pts, col):
    return P('M' + ' L'.join(f'{x} {y}' for x, y in pts) + ' Z', col, 4)


art('bee_triangles_four', S(100, 180, 60), tri([(58, 96), (14, 62), (34, 128)], '#BEE3F8'), tri([(142, 96), (186, 62), (166, 128)], '#BEE3F8'),
    tri([(52, 96), (148, 96), (100, 172)], Y), P('M66 118 H134 M80 140 H120', None, 7), tri([(72, 96), (128, 96), (100, 48)], Y), P('M92 82h0M108 82h0', None, 6), P('M92 52 L84 32 M108 52 L116 32', None, 4))


art('birthday_chart_may_four', S(100, 186, 70), R(50, 14, 100, 172, WHITE, rx=10), R(50, 14, 100, 38, PK, rx=10),
    text('May', 100, 41, 18), *[R(62, 58 + i * 31, 76, 26, [Y, B, G, PU][i], rx=6) + kidface(['kagiso', 'zanele', 'thabo', 'lerato'][i], 80, 71 + i * 31, 10) for i in range(4)])
art('blinking_eye', S(100, 160, 70), P('M24 100 Q100 40 176 100 Q100 160 24 100 Z', WHITE), C(100, 100, 30, BROWN, 4), C(100, 100, 13, INK, 0),
    P('M24 100 Q100 40 176 100 Q100 112 24 100 Z', SKIN2), P('M40 104 l-10 14 M70 110 l-6 16 M100 112 v16 M130 110 l6 16 M160 104 l10 14', None, 4), P('M24 100 Q100 40 176 100', None, 5))
art('boerewors', plate(100, 110, 86), P('M100 110 m-8 0 a8 6 0 1 1 16 0 a20 14 0 1 1 -38 0 a34 24 0 1 1 66 0 a48 32 0 1 1 -94 0', None, 15), P('M100 110 m-8 0 a8 6 0 1 1 16 0 a20 14 0 1 1 -38 0 a34 24 0 1 1 66 0 a48 32 0 1 1 -94 0', None, 9, f'stroke="{BROWN}"'))


def spans(n, x0, y, w):
    o = ''
    for i in range(n):
        o += thing('hand_span', x0 + w * (i + .5), y, w / 170)
    return o


art('book_three_spans', S(100, 180, 92), R(10, 120, 180, 50, BLUE, rx=6), R(16, 126, 168, 38, '#7EA8F2', rx=4, sw=3), spans(3, 10, 76, 60))
art('desk_five_spans', S(100, 184, 94), R(6, 130, 188, 22, TAN, rx=4), P('M18 152 V184 M182 152 V184', None, 8), spans(5, 6, 98, 37.6))
art('desk_six_hand_spans', S(100, 184, 94), R(6, 130, 188, 22, TAN, rx=4), P('M18 152 V184 M182 152 V184', None, 8), spans(6, 6, 104, 31.3))


def cell_row(items, y=100, size=34):
    n = len(items)
    gap = 188 / n
    o = ''
    for i, it in enumerate(items):
        cx = 6 + gap * (i + .5)
        if it is None:
            o += R(cx - gap * .42, y - gap * .42, gap * .84, gap * .84, WHITE, rx=8, sw=4, extra='stroke-dasharray="8 6"') + text('?', cx, y + 10, 26)
        else:
            o += R(cx - gap * .42, y - gap * .42, gap * .84, gap * .84, WHITE, rx=8) + it(cx, y, gap)
    return o


def bread_i(cx, cy, gap):
    return thing('bread', cx, cy, gap / 260)


def egg_i(cx, cy, gap):
    return E(cx, cy + 2, gap * .22, gap * .29, CREAM, 3.5)


art('bread_egg_pattern', cell_row([bread_i, egg_i, bread_i, egg_i, None]))


def loaf_pieces(cuts, y=100):
    o = S(100, 150, 90)
    x = 14
    tot = 172 - 8 * (len(cuts) - 1)
    for i, f in enumerate(cuts):
        w = tot * f
        o += R(x, y - 34, w, 68, '#D9A066', rx=10 if i in (0, len(cuts) - 1) else 3) + P(f'M{x + 6:.0f} {y - 26} h{w - 12:.0f}', None, 4, f'stroke="{CREAM}" opacity=".6"')
        x += w + 8
    return o


art('bread_thirds_equal', loaf_pieces([1 / 3] * 3))


def cups_row(n, y, x0, x1, s=.17):
    return ''.join(thing('cup', x0 + (x1 - x0) * (i + .5) / n, y, s) for i in range(n))


art('bucket_8_cups', S(100, 184, 92), cups_row(4, 50, 4, 110), cups_row(4, 104, 4, 110), thing('bucket', 150, 128, .48), arrow(104, 140, 120, 140, sw=5))
art('bucket_five_litres', S(100, 184, 94), *[bottle(16 + i * 25, 76, .55, '#BEE3F8') for i in range(5)], thing('bucket', 156, 128, .5))


def ladybug(x, y, r=14, spots=2, col=RED):
    o = C(x, y - r * .9, r * .45, INK, 0) + C(x, y, r, col, 3) + P(f'M{x} {y - r} V{y + r}', None, 2.5)
    pts = [(-.45, -.2), (.45, -.2), (-.45, .4), (.45, .4), (0, .62), (-.15, -.55)][:spots]
    return o + ''.join(C(x + a * r, y + b * r, r * .17, INK, 0) for a, b in pts)


def page(x, y, w, hh):
    return R(x, y, w, hh, WHITE, rx=6) + P(f'M{x + w - 16} {y} L{x + w} {y + 16}', None, 3)


art('bug_page_five', S(100, 186, 70), page(30, 12, 140, 172), *[ladybug(x, y, 15) for x, y in ((62, 50), (100, 42), (138, 54), (76, 92), (124, 92))], text('5', 100, 166, 44))
art('bug_book_page', S(100, 184, 94), R(10, 22, 180, 156, '#7EA8F2', rx=8), page(16, 28, 82, 144), page(102, 28, 82, 144),
    *[ladybug(x, y, 12) for x, y in ((40, 62), (74, 62), (57, 96))], text('3', 143, 100, 40), text('three', 143, 148, 15))
art('bug_circles', S(100, 176, 80), C(100, 104, 50, GREEN), C(100, 46, 22, DGREEN), C(78, 92, 12, Y, 3), C(120, 92, 12, Y, 3), C(100, 128, 12, Y, 3), C(92, 44, 5, WHITE, 2), C(108, 44, 5, WHITE, 2))
art('bug_triangles', S(100, 178, 80), tri([(100, 64), (44, 160), (156, 160)], ORANGE), tri([(100, 64), (50, 50), (54, 110)], '#BEE3F8'), tri([(100, 64), (150, 50), (146, 110)], '#BEE3F8'), tri([(82, 64), (118, 64), (100, 30)], PURPLE),
    P('M60 130 L34 140 M140 130 L166 140 M70 150 L48 172 M130 150 L152 172', None, 5))
art('bug_red_spots', S(100, 178, 80), C(100, 54, 20, INK, 0), E(100, 110, 62, 58, Y), P('M100 54 V168', None, 4), *[C(100 + a, 110 + b, 11, RED, 3) for a, b in ((-32, -24), (32, -24), (-34, 18), (34, 18), (-18, 48), (18, 48))],
    P('M92 36 L84 18 M108 36 L116 18', None, 4))
art('bugs_counters', S(100, 180, 92), ladybug(50, 70, 24, 4), ladybug(132, 70, 24, 3, GREEN), text('+', 91, 80, 26), *[C(32 + i * 22, 146, 9, RED, 3) for i in range(4)], *[C(130 + i * 22, 146, 9, Y, 3) for i in range(3)])


def hammer(x, y, s=1):
    return g(x, y, s, R(-6, -10, 12, 80, '#C98B4E', rx=4), P('M-30 -34 L22 -34 L34 -22 L22 -10 L-30 -10 Z', GREY))


art('builder_tools', S(100, 186, 94), hammer(36, 82, 1), thing('spade', 84, 96, .7), thing('sand', 148, 140, .42), brick(118, 50, 66, 24), brick(130, 76, 54, 24, '#C4553A'))


def cake_top(cuts, cx=100, cy=100, r=74):
    o = C(cx, cy, r, CREAM)
    a = 0
    for i, f in enumerate(cuts):
        a2 = a + f * 360
        x1, y1 = cx + r * math.cos(math.radians(a - 90)), cy + r * math.sin(math.radians(a - 90))
        x2, y2 = cx + r * math.cos(math.radians(a2 - 90)), cy + r * math.sin(math.radians(a2 - 90))
        o += P(f'M{cx} {cy} L{x1:.1f} {y1:.1f} A{r} {r} 0 {1 if f > .5 else 0} 1 {x2:.1f} {y2:.1f} Z', [PK, '#FFE2EC'][i % 2], 4)
        a = a2
    return o + C(cx, cy, r, None, 5)


art('cake_quarters_equal', S(100, 182, 70), cake_top([.25] * 4))
art('cake_quarters_unequal', S(100, 182, 70), cake_top([.4, .15, .3, .15]))
art('cake_four_slices', cake_top([.25] * 4, 100, 70, 52), plate(52, 160, 40), plate(148, 160, 40))
art('can_340_ml', S(100, 182, 60), R(56, 24, 88, 152, '#E0453A', rx=14), E(100, 26, 44, 8, GREY, 4), R(56, 74, 88, 60, WHITE, sw=3), text('340 ml', 100, 112, 20), R(56, 24, 88, 152, None, rx=14))
alias('cooldrink_can_340_ml', 'can_340_ml')
art('cherry', S(100, 166, 44), P('M76 116 Q84 60 116 36 Q120 70 128 116', None, 5, f'stroke="{DGREEN}"'), thing('leaf', 128, 40, .16), C(76, 126, 22, '#C2182B'), C(128, 126, 22, '#C2182B'), C(70, 118, 5, WHITE, 0), C(122, 118, 5, WHITE, 0))
art('chickens_legs_pattern', S(100, 170, 94), *[thing('chicken', 26 + i * 49, 84, .3) + text(str(2 + 2 * i), 26 + i * 49, 160, 26) for i in range(4)])


# ---- children doing things
def height_chart(x, y0=20, y1=184, w=26):
    o = R(x, y0, w, y1 - y0, WHITE, rx=4)
    for i, c in enumerate([RED, ORANGE, Y, GREEN, BLUE, PURPLE]):
        hh = (y1 - y0) / 6
        o += R(x + 3, y1 - (i + 1) * hh + 2, w - 6, hh - 4, c, rx=2, sw=0)
    return o + P(''.join(f'M{x} {y0 + i * (y1 - y0) / 12:.0f} h10' for i in range(1, 12)), None, 3) + R(x, y0, w, y1 - y0, None, rx=4)


art('child_tall_chart', S(100, 186, 70), height_chart(46), who_('thabo', 118, 186, 1.0))
art('child_short_chart', S(100, 186, 70), height_chart(46), who_('lerato', 118, 186, .58))


def by_height(hs, hi, names):
    o = S(100, 182, 92)
    for i, (hh, n) in enumerate(zip(hs, names)):
        cx = 40 + i * 60
        if i == hi:
            o += E(cx, 182 - hh * .5, 30, hh * .58, '#FFE08A', 0)
        o += peg(n, cx, 180, hh)
    return o


art('child_tallest', by_height([96, 150, 120], 1, ['zanele', 'kagiso', 'anika']))
art('child_shortest', by_height([120, 150, 80], 2, ['zanele', 'kagiso', 'anika']))


def blocks_up(n, x, by, s, cols=(RED, Y, BLUE, GREEN)):
    return ''.join(R(x, by - (i + 1) * s, s, s, cols[i % len(cols)], rx=3, sw=3) for i in range(n))


art('children_height_blocks', S(100, 184, 94), blocks_up(5, 14, 182, 20), peg('anika', 66, 182, 100), blocks_up(7, 166, 182, 20), peg('thabo', 124, 182, 140),
    nametag('Anika', 54, 4, 78), nametag('Thabo', 146, 2, 78))
art('dino_toy_blocks_six', S(100, 184, 92), thing('dinosaur', 70, 127, .74), blocks_up(6, 158, 182, 17))
art('children_row_kagiso_middle', S(100, 184, 94), who_('zanele', 36, 184, .62), who_('kagiso', 100, 184, .62), who_('lerato', 164, 184, .62), nametag('Kagiso', 100, 30, 92))
art('child_drawing_dots', S(100, 186, 90), who_('naledi', 56, 186, .76, arms='point'), R(104, 70, 86, 104, WHITE, rx=6), *[C(120 + (i % 3) * 16, 96 + (i // 3) * 18, 5, INK, 0) for i in range(5)],
    text('+', 147, 120, 16), *[C(164 + (i % 2) * 14, 96 + (i // 2) * 18, 5, INK, 0) for i in range(3)], P('M118 152 h60', None, 4, 'stroke-dasharray="6 6"'))
art('child_listening_story', S(100, 186, 90), who_('mandla', 128, 186, .8, arms='ear'), bubble_say(8, 16, 84, 70, (60, 110)), book(50, 52, 46, RED), notes(150, 54, BLUE))
art('child_makes_pattern', S(100, 186, 90), who_('ayanda', 40, 186, .72, arms='point'), *[shp('triangle' if i % 2 == 0 else 'circle', 90 + i * 30, 150, 24, [ORANGE, BLUE][i % 2]) for i in range(4)], R(142, 46, 50, 50, WHITE, rx=8), text('?', 167, 82, 30))
art('child_thinking_counters', S(100, 186, 90), who_('sipho', 60, 186, .8, arms='chest'), think(142, 52, 96, 76, ''.join(C(116 + (i % 3) * 26, 40 + (i // 3) * 24, 9, [RED, Y][i // 3], 3) for i in range(6))))
art('child_thinking_story', S(100, 186, 90), who_('zanele', 60, 186, .8, arms='chest'), think(142, 52, 96, 76, book(124, 52, 34, GREEN) + text('?', 160, 64, 26)))


def basin(x, y):
    return R(x - 4, y - 72, 8, 30, GREY, sw=3) + P(f'M{x - 4} {y - 72} h-22', None, 8, f'stroke="{GREY}"') + P(f'M{x - 44} {y - 40} L{x + 44} {y - 40} Q{x + 40} {y} {x} {y} Q{x - 40} {y} {x - 44} {y - 40} Z', WHITE) + C(x + 30, y - 52, 6, '#BEE3F8', 2) + C(x + 40, y - 62, 4, '#BEE3F8', 2)


art('child_washing_hands', S(100, 186, 90), who_('thabo', 70, 186, .82, arms='give'), basin(138, 136), P('M138 136 V186', None, 10))
art('dinosaur_steps', S(100, 186, 92), thing('dinosaur', 64, 104, .6), who_('lerato', 150, 186, .78, arms='out', legs='walk'), footprint(100, 172, .4), footprint(118, 160, .4))


# ---- sounds
def clap_icon(x, y, s=1):
    hand = 'M-14 34 L-16 -6 Q-16 -34 0 -36 Q16 -34 16 -6 L14 34 Z'
    fl = P('M-8 -34 V-12 M0 -36 V-12 M8 -34 V-12', None, 3, 'opacity=".45"')
    return g(x, y, s, g(-15, 0, 1, P(hand, SKIN3), fl, rot=-16), g(15, 0, 1, P(hand, SKIN3), fl, rot=16), P('M-28 -38 l-10 -10 M0 -44 v-14 M28 -38 l10 -10', None, 4))


def stamp_icon(x, y, s=1):
    return g(x, y, s, P('M-14 -38 L8 -38 L10 6 L30 12 Q38 24 30 30 L-14 30 Z', BROWN), P('M-34 40 H40 M-40 30 l-8 -6 M46 30 l8 -6', None, 4))


def click_icon(x, y, s=1):
    return g(x, y, s, R(-22, -14, 40, 50, SKIN3, rx=12), P('M-10 -12 L-6 -44 Q-4 -50 2 -48 L4 -14', SKIN3, 4), P('M8 -10 Q20 -30 6 -40', None, 9), P('M8 -10 Q20 -30 6 -40', None, 3, f'stroke="{SKIN3}"'), P('M-6 10 h18 M-6 22 h18', None, 3, 'opacity=".4"'), P('M20 -52 l8 -8 M28 -40 h12 M10 -60 v-12', None, 4))


art('clap', S(100, 180, 60), clap_icon(100, 104, 1.6))
art('clap_icon', S(100, 180, 60), clap_icon(100, 104, 1.6))
art('click', S(100, 180, 60), click_icon(100, 104, 1.6))
art('clap_stamp_pattern', S(100, 150, 94), clap_icon(28, 100, .7), stamp_icon(76, 100, .7), clap_icon(124, 100, .7), stamp_icon(172, 100, .7))
art('chirp', S(100, 170, 60), thing('bird', 84, 110, .56), P('M136 70 l10 -6 l-2 10 l10 -6 M144 92 h18', None, 5, f'stroke="{BLUE}"'))


# ---- chocolate, cookies, dominoes, dice
def choc_bar(n, x=20, y=70, w=160, hh=60):
    o = R(x, y, w, hh, '#7A4A2A', rx=6)
    o += P(''.join(f'M{x + w * i / n:.1f} {y}V{y + hh}' for i in range(1, n)), None, 4, f'stroke="{CREAM}"')
    return o + ''.join(R(x + w * i / n + 6, y + 8, w / n - 12, hh - 16, '#8F5A35', rx=3, sw=0) for i in range(n)) + R(x, y, w, hh, None, rx=6)


art('chocolate_bar_3_parts', S(100, 140, 86), choc_bar(3))
art('chocolate_five_parts', S(100, 140, 86), choc_bar(5))


def cookie(x, y, r=16):
    return C(x, y, r, '#D9A066', 3.5) + P(f'M{x - r * .3:.0f} {y - r * .3:.0f}h0M{x + r * .35:.0f} {y}h0M{x - r * .1:.0f} {y + r * .45:.0f}h0', None, 5, f'stroke="{BROWN}"')


def cookie_split(left, right):
    o = S(100, 176, 92) + plate(52, 120, 46) + plate(148, 120, 46) + P('M100 30 V180', None, 4, 'stroke-dasharray="8 8"')
    for side, n in ((52, left), (148, right)):
        o += ''.join(cookie(side + ((i % 2) - .5) * 34 if n > 1 else side, 70 + (i // 2) * 34, 15) for i in range(n))
    return o


art('cookies_6_halves_3_3', cookie_split(3, 3))
art('cookies_6_halves_4_2', cookie_split(4, 2))


def pips(n, cx, cy, d):
    pos = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
           5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}[n]
    return ''.join(C(cx + a * d, cy + b * d, d * .42, INK, 0) for a, b in pos)


def domino(a, b):
    return S(100, 160, 90) + R(14, 56, 172, 88, WHITE, rx=14) + P('M100 64 V136', None, 5) + pips(a, 57, 100, 22) + pips(b, 143, 100, 22)


art('domino_five_three', domino(5, 3))
art('domino_three_four', domino(3, 4))
art('dice_four_and_three', S(100, 160, 90), g(52, 100, 1, R(-38, -38, 76, 76, WHITE, rx=12), pips(4, 0, 0, 18)), text('+', 100, 112, 26), g(148, 100, 1, R(-38, -38, 76, 76, WHITE, rx=12), pips(3, 0, 0, 18)))
art('dice_and_money_box', S(100, 178, 92), g(46, 120, 1, R(-30, -30, 60, 60, WHITE, rx=10), pips(5, 0, 0, 14)), R(98, 86, 90, 86, GREEN, rx=10), R(126, 96, 34, 8, INK, rx=4, sw=0), coin('r1', 118, 52, 18), coin('r2', 162, 44, 18))


# ---- pictures that are already drawn under another name
for _a, _b in (('hot_tea', 'hot_cup'), ('ice_cream_cone', 'ice_cream'), ('helpers_community', 'community_helpers'), ('glass_jar', 'jar'),
               ('ice_cubes', 'ice'), ('going_to_bed', 'bedtime'), ('fruit_apple', 'apple'), ('fruit_banana', 'banana'), ('fruit_orange', 'orange'),
               ('fruit_pumpkin', 'pumpkin'), ('icon_bus', 'bus'), ('icon_car', 'car'), ('icon_taxi', 'taxi'), ('icon_walk', 'walk'),
               ('jersey_icon', 'jersey'), ('jersey_red', 'jersey'), ('hat_icon', 'hat'), ('family_four', 'family_of_four'), ('fork_icon', 'fork'),
               ('hut_triangle_roof', 'hut'), ('leaves and stones', 'leaves_and_stones')):
    alias(_a, _b)
art('jersey_blue', S(100, 182, 58), body('jersey').replace(RED, BLUE))
art('jersey_green', S(100, 182, 58), body('jersey').replace(RED, GREEN))


# ---- charts and boards
def bday_chart():
    o = S(100, 186, 94) + R(6, 10, 188, 176, WHITE, rx=8)
    cnt = [2, 3, 1, 4, 2, 4, 3, 1, 2, 4, 3, 2]
    for m in range(12):
        x, base = 12 + (m % 6) * 30.5, 74 if m < 6 else 160
        o += ''.join(R(x + 3, base - (k + 1) * 13, 22, 11, [PK, B, G, Y][(m + k) % 4], rx=2, sw=2.5) for k in range(cnt[m]))
        o += text(str(m + 1), x + 14, base + 20, 12, sw=2.4)
    return o + P('M12 76 H188 M12 162 H188', None, 3) + P('M12 98 H188', None, 3, 'stroke-dasharray="6 6"')


art('class_birthday_chart', bday_chart())
art('class_question_board', S(100, 186, 94), R(8, 14, 184, 150, DGREEN, rx=8), R(8, 14, 184, 150, None, rx=8, sw=8, extra=f'stroke="{TAN}"'), C(100, 54, 22, WHITE), text('?', 100, 66, 30),
    *[R(26 + (i % 3) * 22, 92 + (i // 3) * 24, 18, 18, Y, rx=2, sw=3) for i in range(5)], *[R(120 + (i % 3) * 22, 92 + (i // 3) * 24, 18, 18, PK, rx=2, sw=3) for i in range(4)], P('M100 86 V156', None, 4, f'stroke="{WHITE}" stroke-dasharray="6 6"'))
art('classroom_map_arrows', R(8, 8, 184, 184, '#FFF1D6', rx=10), *[R(30 + c * 54, 30 + r * 44, 36, 22, TAN, rx=3) for r in range(3) for c in range(3)],
    R(18, 162, 30, 22, PURPLE, rx=4), C(156, 168, 12, SKIN1, 4), P('M156 150 V58 H98', None, 9, f'stroke="{RED}"'), P('M110 48 L98 58 L110 68', None, 6, f'stroke="{RED}"'),
    *[C(156, 150 - i * 32, 4, WHITE, 0) for i in range(1, 4)])


def toy(kind, x, y, col):
    if kind == 'ball':
        return C(x, y, 14, col, 3.5) + P(f'M{x - 14} {y} Q{x} {y + 8} {x + 14} {y}', None, 3)
    if kind == 'block':
        return R(x - 13, y - 13, 26, 26, col, rx=3, sw=3.5)
    return mcar(x, y, .5, col)


art('colour', S(100, 176, 92), E(52, 110, 46, 60, '#FFE2E0', 4), E(148, 110, 46, 60, '#DDEBFF', 4),
    toy('ball', 40, 80, RED), toy('block', 64, 112, RED), toy('car', 46, 144, RED), toy('ball', 160, 80, BLUE), toy('block', 136, 112, BLUE), toy('car', 154, 144, BLUE))
art('corners', S(100, 160, 90), shp('square', 54, 100, 70, ORANGE), shp('triangle', 146, 104, 74, GREEN),
    *[C(x, y, 7, RED, 3) for x, y in ((19, 65), (89, 65), (19, 135), (89, 135), (146, 64), (106, 134), (186, 134))])
art('curved_sides', S(100, 160, 90), shp('circle', 54, 100, 72, BLUE), E(148, 100, 40, 28, PU, 4))
art('flat_shape', S(100, 160, 90), shp('square', 50, 100, 60, Y), shp('circle', 108, 100, 56, PK), shp('triangle', 164, 104, 56, G))
art('does_not_repeat', pat([('c', RED), ('t', BLUE), ('star', Y), ('s', GREEN), ('t', RED), ('s', ORANGE)]))
art('does_not_roll', S(100, 170, 90), thing('box', 60, 110, .55), R(124, 92, 54, 54, BLUE, rx=4), P('M124 92 L140 76 L194 76 L178 92 Z M178 146 L194 130 L194 76', '#7EA8F2', 4))
art('crayon_and_clips', S(100, 170, 92), crayon(100, 70, BLUE, rot=90, s=2.8), *[g(28 + i * 36, 132, 1, P('M-16 -6 H12 Q18 -6 18 0 Q18 6 12 6 H-12 Q-16 6 -16 2 Q-16 -2 -12 -2 H10', None, 5, 'stroke="#6B7280"')) for i in range(5)])
art('cutlery_containers', S(100, 182, 94), thing('spoon', 30, 92, .42), thing('fork', 66, 92, .42), thing('cup', 118, 120, .36), thing('tin_can', 166, 112, .4))
art('drawn_pattern_triangle_circle', S(100, 184, 92), page(14, 30, 172, 120), *[shp('triangle' if i % 2 == 0 else 'circle', 42 + i * 39, 92, 26, [RED, BLUE][i % 2]) for i in range(4)], crayon(150, 168, RED, rot=60, s=.9))


# ---- daily life
art('eating_an_apple', S(100, 186, 60), holding('kagiso', 'apple', 100, 186, .9, arms='mouth', ts=.2, dx=-4, dy=-4))
art('eating_supper', R(0, 0, 200, 200, '#FFF1D6', sw=0), R(120, 20, 60, 50, NIGHT, rx=4), C(160, 40, 9, '#F2C94C', 3), dot(136, 34, 2, WHITE),
    who_('zanele', 70, 168, .72, legs='sit'), R(10, 128, 180, 14, TAN, rx=4), P('M24 142 V196 M176 142 V196', None, 8), plate(120, 124, 30, thing('pap', 120, 114, .14)))
art('face_eyes_ears', S(100, 186, 70), E(26, 104, 14, 22, SKIN2), E(174, 104, 14, 22, SKIN2), C(100, 104, 74, SKIN2), P('M40 72 Q100 6 160 72 Q100 46 40 72 Z', HAIR),
    E(72, 98, 12, 14, WHITE, 4), E(128, 98, 12, 14, WHITE, 4), C(72, 100, 6, INK, 0), C(128, 100, 6, INK, 0), P('M80 140 Q100 156 120 140', None, 5))


def family(names, label):
    o = S(100, 184, 92)
    n = len(names)
    for i, (nm, hh) in enumerate(names):
        o += peg(nm, 100 + (i - (n - 1) / 2) * 42, 184, hh)
    return o + nametag(label, 100, 6, 120)


art('family_botha', family([('pieter', 130), ('anika', 120), ('thandi', 80)], 'Botha'))
art('family_dube', family([('sipho', 132), ('zola', 122), ('lebo', 84), ('jabu', 70)], 'Dube'))
art('family_khumalo', family([('mandla', 132), ('lerato', 120), ('thabo', 86), ('zanele', 72)], 'Khumalo'))
art('family_mokoena', family([('kagiso', 132), ('naledi', 122), ('neo', 90), ('ayanda', 76)], 'Mokoena'))
art('family_naidoo', family([('boy', 130), ('girl', 122), ('zola', 80)], 'Naidoo'))
art('family_five', S(100, 186, 94), who_('gogo', 28, 186, .62), peg('mandla', 66, 186, 140), peg('naledi', 106, 186, 130), peg('lerato', 142, 186, 92), peg('thabo', 176, 186, 80))


def feet(shoe, col, sole=WHITE):
    o = S(100, 176, 86)
    for x in (66, 134):
        o += R(x - 12, 14, 24, 112, SKIN2, sw=4)
        if shoe == 'school':
            o += P(f'M{x - 18} 122 L{x + 14} 122 Q{x + 40} 128 {x + 44} 152 L{x - 22} 152 Z', col) + R(x - 22, 150, 66, 10, INK, rx=4, sw=0)
        else:
            o += P(f'M{x - 18} 116 L{x + 12} 116 Q{x + 42} 124 {x + 46} 150 L{x - 22} 150 Z', col) + R(x - 22, 146, 70, 14, sole, rx=5) + P(f'M{x - 4} 124 l8 0 M{x + 4} 132 l8 0', None, 3)
    return o


art('feet_shoes_black', feet('school', '#2B2F3A'))
art('feet_shoes_brown', feet('school', BROWN))
art('feet_takkies_blue', feet('takkie', BLUE))
art('feet_takkies_red', feet('takkie', RED))
art('feet_takkies_white', feet('takkie', WHITE, GREY))


def hand_up(n, col=SKIN2):
    o = S(100, 186, 50)
    fx = [(-30, -66), (-12, -84), (6, -86), (24, -78)]
    for i, (x, y) in enumerate(fx):
        top = y if i < n else -40
        o += R(x - 8, top, 16, -top + 4, col, rx=8)
    o += R(-40, -44, 74, 76, col, rx=18) + P(''.join(f'M{x - 6} -36 h12 ' for i, (x, y) in enumerate(fx) if i >= n), None, 3, 'opacity=".4"') + P('M-40 -6 Q-20 -14 -4 -2', None, 4)
    o += R(-32, 30, 58, 36, SKIN2, rx=8)
    return S(100, 190, 44) + g(104, 118, 1.15, o[len(S(100, 186, 50)):])


for _n in (2, 3, 4):
    art(f'fingers_{_n}', hand_up(_n))


def months(lo, hi):
    o = S(100, 176, 90)
    for i in range(12):
        x, y = 14 + (i % 4) * 44, 24 + (i // 4) * 50
        on = lo <= i + 1 <= hi
        o += R(x, y, 40, 44, '#FFE08A' if on else WHITE, rx=6) + R(x, y, 40, 10, RED if on else GREY, rx=4, sw=0) + R(x, y, 40, 44, None, rx=6) + text(str(i + 1), x + 20, y + 36, 16)
    return o


art('first_six_months', months(1, 6))
art('last_six_months', months(7, 12))


def flag(cells, cols=2, rows=1):
    o = S(100, 186, 50) + P('M34 30 V186', None, 8, f'stroke="{BROWN}"') + C(34, 26, 7, GOLD, 3)
    w, hh = 136 / cols, 90 / rows
    for i in range(cols * rows):
        o += R(38 + (i % cols) * w, 34 + (i // cols) * hh, w, hh, BLUE if i in cells else WHITE, sw=3)
    return o + R(38, 34, 136, 90, None, sw=5)


art('flag_one_half', flag([0], 2, 1))
art('flag_one_quarter', flag([0], 2, 2))


# ---- food, fruit and forks
def drumstick(x, y, s=1):
    return g(x, y, s, P('M-30 -10 Q-34 -40 -6 -40 Q22 -38 18 -12 Q14 6 -4 10 Q-24 12 -30 -10 Z', '#C8792E'), P('M4 8 L22 30', None, 14), P('M4 8 L22 30', None, 7, f'stroke="{WHITE}"'), C(24, 34, 7, WHITE, 3), C(30, 28, 7, WHITE, 3))


def food_plate(inner):
    return S(100, 166, 84) + E(100, 130, 84, 34, WHITE, 5) + E(100, 128, 60, 22, None, 3, f'stroke="{GREY}"') + inner


art('food_boerewors', food_plate(g(100, 116, .5, P('M100 110 m-8 0 a8 6 0 1 1 16 0 a20 14 0 1 1 -38 0 a34 24 0 1 1 66 0 a48 32 0 1 1 -94 0', None, 15, 'transform="translate(-100 -110)"'), P('M100 110 m-8 0 a8 6 0 1 1 16 0 a20 14 0 1 1 -38 0 a34 24 0 1 1 66 0 a48 32 0 1 1 -94 0', None, 9, f'stroke="{BROWN}" transform="translate(-100 -110)"'))))
art('food_chicken', food_plate(drumstick(96, 110, 1.1)))
art('food_mielies', food_plate(g(100, 112, 1, thing('mielie', -24, 0, .4, ), thing('mielie', 24, 0, .4))))
art('food_pap', food_plate(P('M50 124 Q52 80 100 78 Q148 80 150 124 Z', '#FBF3DC')))
art('food_pictures_pile', S(100, 182, 92), *[g(x, y, 1, R(-30, -30, 60, 60, WHITE, rx=6), thing(sl, 0, 0, .24), rot=r) for x, y, r, sl in
    ((48, 60, -8, 'apple'), (110, 52, 6, 'carrot'), (160, 76, -4, 'banana'), (60, 128, 8, 'mielie'), (122, 120, -6, 'pear'), (168, 146, 10, 'orange'))])


def pfork(col, x=100, y=100, s=1):
    return g(x, y, s, P('M-22 -80 V-46 Q-22 -26 0 -26 Q22 -26 22 -46 V-80 M-7 -80 V-46 M7 -80 V-46', None, 9), P('M-22 -80 V-46 Q-22 -26 0 -26 Q22 -26 22 -46 V-80 M-7 -80 V-46 M7 -80 V-46', None, 4, f'stroke="{col}"'), R(-7, -28, 14, 110, col, rx=7))


art('fork_blue', S(100, 186, 30), pfork(BLUE))
art('fork_red', S(100, 186, 30), pfork(RED))
art('fruit_basket', S(100, 178, 84), thing('banana', 76, 96, .4), thing('orange', 124, 100, .3), thing('apple', 96, 112, .3), thing('pear', 140, 116, .26),
    P('M26 120 L174 120 L158 176 L42 176 Z', '#C98B4E'), P('M32 138 H168 M38 156 H162', None, 3, 'opacity=".4"'))
art('fruit_group_four', S(100, 176, 90), thing('apple', 50, 64, .34), thing('banana', 148, 64, .36), thing('orange', 50, 138, .32), thing('pear', 148, 136, .32))


def fruit_i(sl):
    return lambda cx, cy, gap: thing(sl, cx, cy, gap / 260)


art('fruit_pattern_apple_banana', cell_row([fruit_i('apple'), fruit_i('banana'), fruit_i('apple'), fruit_i('banana'), None]))
art('gloves_one_pair', S(100, 180, 92), thing('glove_five_fingers', 58, 100, .6), g(142, 100, 1, '<g transform="scale(-1 1)">' + thing('glove_five_fingers', 0, 0, .6) + '</g>'))
art('gogo_bread_milk', S(100, 186, 94), who_('gogo', 46, 186, .82), thing('bread', 112, 58, .32), price_tag('R10', 160, 58, .38), thing('milk', 112, 132, .36), price_tag('R8', 160, 136, .38))


# ---- footsteps, patterns that go up, down and grow
art('forward', S(100, 186, 70), footprint(64, 130, .9), footprint(104, 80, .9), P('M162 150 V50 M140 74 L162 50 L184 74', None, 20), P('M162 150 V50 M140 74 L162 50 L184 74', None, 10, f'stroke="{GREEN}"'))


def dot_stacks(ns, col):
    o = S(100, 170, 92)
    for i, n in enumerate(ns):
        o += ''.join(C(30 + i * 46, 160 - k * 22, 9, col, 3) for k in range(n))
    return o


art('going_up', dot_stacks([1, 3, 5, 7], BLUE), arrow(30, 70, 120, 28, GREEN, 6))
art('going_down', dot_stacks([7, 5, 3, 1], ORANGE), arrow(80, 28, 170, 70, RED, 6))


def jumps(nums, col):
    n = len(nums)
    o = S(100, 160, 92) + P('M10 120 H190', None, 5)
    xs = [22 + i * 156 / (n - 1) for i in range(n)]
    for i, (x, v) in enumerate(zip(xs, nums)):
        o += P(f'M{x:.0f} 112 V128', None, 4) + text(str(v), x, 156, 18)
        if i:
            o += P(f'M{xs[i - 1]:.0f} 106 Q{(x + xs[i - 1]) / 2:.0f} 52 {x:.0f} 106', None, 5, f'stroke="{col}"')
    return o


art('jumps_in_fives', jumps([5, 10, 15, 20], ORANGE))
art('jumps_in_tens', jumps([10, 20, 30, 40], BLUE))
art('frog_jumps_threes', jumps([0, 3, 6, 9, 12], GREEN), thing('frog', 178, 80, .18))
art('frog_on_number_line', S(100, 160, 92), P('M10 120 H190', None, 5), *[P(f'M{14 + i * 17.2:.0f} 112 V128', None, 4) + text(str(i), 14 + i * 17.2, 152, 12, sw=2.4) for i in range(11)],
    P('M48 106 Q65 66 83 106', None, 5, f'stroke="{GREEN}"'), thing('frog', 83, 84, .22))
art('growing_squares', S(100, 176, 92), R(14, 132, 26, 26, B), R(62, 106, 26, 26, B), R(62, 132, 26, 26, B), *[R(116, 80 + k * 26, 26, 26, B) for k in range(3)], R(152, 80, 34, 34, WHITE, sw=4, extra='stroke-dasharray="8 6"'), text('?', 169, 106, 20))
art('growing_a_tree', S(100, 186, 94), thing('seed', 20, 160, .2), arrow(36, 160, 48, 160, sw=4), thing('seedling', 78, 138, .5), arrow(104, 150, 116, 150, sw=4), tree(160, 186, .62))
art('growing_up', S(100, 186, 94), baby(26, 156, .7), arrow(48, 156, 60, 156, sw=4), peg('lerato', 82, 186, 90), arrow(104, 150, 118, 150, sw=4), who_('naledi', 158, 186, .72, hairstyle='bun', skirt=True))
art('guess_eyes_closed', S(100, 186, 70), who_('mandla', 100, 186, .9, arms='point', face='sleep'), C(160, 46, 20, WHITE), text('?', 160, 58, 26))
art('hammer', S(100, 180, 80), hammer(80, 78, 1.4), P('M150 176 V120', None, 6, f'stroke="{GREY}"'), R(138, 112, 24, 8, GREY, rx=2, sw=3), R(120, 176, 70, 8, TAN, sw=3))
art('heart_line_middle', S(100, 180, 70), thing('heart', 100, 100, .86), P('M100 14 V186', None, 5, f'stroke="{BLUE}" stroke-dasharray="10 8"'))


def shoe_vs(item, heavier):
    return S(100, 186, 70) + balance(item, thing('shoe', 0, -16, .3), 1 if heavier else -1)


art('heavier_than_shoe', shoe_vs(R(-26, -26, 52, 26, '#D9663F', rx=2), True))
art('lighter_than_shoe', shoe_vs(thing('feather', 0, -16, .3), False))
art('height_chart_class', S(100, 186, 92), height_chart(14), peg('thabo', 72, 186, 134), peg('zanele', 122, 186, 108), peg('pieter', 168, 186, 86))


def hexagon(shade, mode=6, col=PURPLE):
    cx, cy, r = 100, 100, 78
    pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
    o = S(100, 186, 70)
    if mode == 6:
        for i in range(6):
            a, b = pts[i], pts[(i + 1) % 6]
            o += P(f'M{cx} {cy} L{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f} Z', col if i < shade else WHITE, 4)
    else:
        for i in range(3):
            a, b, c = pts[2 * i], pts[2 * i + 1], pts[(2 * i + 2) % 6]
            o += P(f'M{cx} {cy} L{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f} L{c[0]:.1f} {c[1]:.1f} Z', col if i < shade else WHITE, 4)
    return o


art('hexagon_one_sixth', hexagon(1))
art('hexagon_two_sixths', hexagon(2))
art('hexagon_one_third', hexagon(1, 3))


def hexcell(x, y, r, col=GOLD):
    return P('M' + ' L'.join(f'{x + r * math.cos(math.radians(a)):.1f} {y + r * math.sin(math.radians(a)):.1f}' for a in range(0, 360, 60)) + ' Z', col, 4)


art('honeycomb', R(8, 8, 184, 184, '#FFF1C2', rx=14, sw=0), *[hexcell(28 + c * 39, 30 + r * 45 + (22 if c % 2 else 0), 24, GOLD if (r + c) % 3 else '#F7B733') for c in range(5) for r in range(4)], R(8, 8, 184, 184, None, rx=14))
def chart_part():
    o = S(100, 176, 92) + R(10, 30, 180, 132, WHITE, rx=6)
    for r in range(3):
        for c in range(5):
            v = 86 + r * 10 + c
            x, y = 10 + c * 36, 30 + r * 44
            if c == 4:
                o += R(x, y, 36, 44, '#FFE08A', sw=0)
            o += text(str(v), x + 18, y + 27, 10, sw=2.2)
    return o + P('M46 30 V162 M82 30 V162 M118 30 V162 M154 30 V162 M10 74 H190 M10 118 H190', None, 2) + R(10, 30, 180, 132, None, rx=6)


art('hundred_chart_tens', chart_part())
art('kitchen_scale', S(100, 184, 80), R(34, 104, 132, 76, WHITE, rx=12), scale_dial(100, 142, 28, 60), P('M40 100 H160', None, 6), P('M44 96 L156 96 Q148 58 100 58 Q52 58 44 96 Z', SKY))
art('ladybird_spots_five', S(100, 184, 70), ladybug(100, 108, 66, 5))
art('ladybirds_four_three', S(100, 176, 94), *[ladybug(20 + i * 28, 104, 13, 2) for i in range(4)], text('+', 128, 114, 22), *[ladybug(x, y, 13, 2) for x, y in ((154, 88), (182, 88), (168, 124))])


def stone(x, y, s=1, col=GREY):
    return g(x, y, s, P('M-18 10 Q-22 -6 -8 -12 Q6 -18 16 -8 Q24 4 14 12 Q0 16 -18 10 Z', col, 4))


art('leaf_stone_pattern', cell_row([lambda cx, cy, gap: mini('leaf', cx, cy, gap * .3, GREEN), lambda cx, cy, gap: stone(cx, cy, gap / 50),
                                    lambda cx, cy, gap: mini('leaf', cx, cy, gap * .3, GREEN), lambda cx, cy, gap: stone(cx, cy, gap / 50), None]))
art('leaves_and_stones', S(100, 176, 92), E(52, 110, 46, 58, '#DFF5DF', 4), E(148, 110, 46, 58, '#ECEEF2', 4),
    *[mini('leaf', x, y, 13, [GREEN, DGREEN, '#9BC53D'][i % 3]) for i, (x, y) in enumerate(((40, 80), (64, 94), (38, 120), (62, 136), (50, 156)))],
    *[stone(x, y, .8) for x, y in ((136, 80), (160, 100), (138, 124), (162, 142))])


def leaf_grid(n, cols):
    return S(100, 182, 92) + ''.join(mini('leaf', 100 + ((i % cols) - (min(cols, n - (i // cols) * cols) - 1) / 2) * 36, 100 + (i // cols - (-(-n // cols) - 1) / 2) * 34, 13, [GREEN, DGREEN, '#9BC53D', ORANGE][i % 4]) for i in range(n))


art('leaves_fourteen', leaf_grid(14, 5))
art('leaves_twelve', leaf_grid(12, 4))
art('leaves_swept_five', S(100, 184, 92), thing('broom', 52, 108, .66), *[mini('leaf', x, y, 13, [GREEN, ORANGE, '#9BC53D'][i % 3]) for i, (x, y) in enumerate(((112, 156), (140, 166), (168, 154), (126, 134), (158, 132)))])


def lemon(x, y, s=1):
    return g(x, y, s, P('M-50 0 Q-56 -10 -46 -14 Q-30 -44 0 -44 Q30 -44 46 -14 Q56 -10 50 0 Q56 10 46 14 Q30 44 0 44 Q-30 44 -46 14 Q-56 10 -50 0 Z', '#FFE14D'), P('M-24 -22 Q-10 -30 6 -30', None, 4, f'stroke="{WHITE}"'))


art('lemon', S(100, 158, 60), lemon(100, 104, 1.1))
art('lemon_and_strawberry', S(100, 160, 92), lemon(56, 104, .8), thing('strawberry', 146, 100, .5))

art('friends_bench_five', S(100, 186, 94), thing('bench', 100, 126, .92), *[peg(n, 28 + i * 36, 152, 84) for i, n in enumerate(['kagiso', 'anika', 'thabo', 'zanele', 'pieter'])])


def party_kid(n, x, y, hh, col):
    k = hh / 100
    return peg(n, x, y, hh) + P(f'M{x - 10 * k:.0f} {y - 92 * k:.0f} L{x} {y - 122 * k:.0f} L{x + 10 * k:.0f} {y - 92 * k:.0f} Z', col, 3)


art('friends_party_eight', R(0, 0, 200, 200, '#FFF1D6', sw=0), P('M0 18 Q50 40 100 18 Q150 40 200 18', None, 3),
    *[tri([(x - 7, 22 + (6 if x % 50 else 0)), (x + 7, 22 + (6 if x % 50 else 0)), (x, 36 + (6 if x % 50 else 0))], c) for x, c in ((25, RED), (75, Y), (125, BLUE), (175, GREEN))],
    *[party_kid(n, 26 + (i % 4) * 49, 120 if i < 4 else 190, 66, [RED, Y, BLUE, GREEN][i % 4]) for i, n in enumerate(['kagiso', 'anika', 'thabo', 'zanele', 'pieter', 'lerato', 'mandla', 'naledi'])])
