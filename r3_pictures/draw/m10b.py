# Grades R-3 maths pictures, batch 10b (2026-12 maths packs): number cards,
# number sentences, number lines, number patterns, money, place value.
# Every printed number or word comes from the slug itself (or the shared
# number-name rule); the rules walk the pack slugs (content.pack).
from sk import *
import lib
from content import pack, words
from numwords import words_to_int, int_to_words
from g_text import CARDCOL
from g_numbers import name_card
from g_maths import sumcard
from t04 import sent
from t05 import track, grid
from t06 import sh
from t09 import card2

OPS = {'plus': '+', 'minus': '-', 'times': '*', 'div': '%', 'eq': '=', 'and': 'and'}
UNIT1 = {'hundreds': 'hundred', 'tens': 'ten', 'ones': 'one', 'hours': 'hour', 'fifths': 'fifth', 'quarters': 'quarter', 'thirds': 'third', 'halves': 'half'}
PARTS = {'halves': 2, 'thirds': 3, 'quarters': 4, 'fifths': 5}


def new(pattern, keep=None):
    """Pack slugs matching pattern that no earlier rule has drawn."""
    return [s for s in pack(pattern, keep) if s not in lib.ALL and s not in lib.ALIAS]


def is_num(t):
    return t.isdigit() or (t not in ('and', '') and words_to_int(t) is not None)


def num(t):
    """A number token from a slug: digits or a number word."""
    return int(t) if t.isdigit() else words_to_int(t)


def tokens(parts):
    """Slug parts -> number-sentence tokens; None is a box. An '=' goes in
    where two numbers (or a number and a box) meet."""
    out = []
    ops = set(OPS.values())
    for p in parts:
        t = None if p == 'box' else OPS.get(p, str(num(p)) if is_num(p) else p)
        if out and t not in ops and out[-1] not in ops:
            out.append('=')
        out.append(t)
    return out


def mcard(lines, sl, col=None):
    """A number card like the other printed cards."""
    sz = min(fit(l, 150, 40) for l in lines)
    return S(100, 170, 80) + card(lines, 14, 46, 172, 112, col=col or CARDCOL[h(sl) % 6], size=sz)


def sentence_card(toks, col=WHITE, y=60, hgt=84):
    return S(100, y + hgt + 18, 80) + num_sentence(toks, 14, y, 172, hgt, col=col)


# ------------------------------------------------------------ number cards
for sl in new(r'card_[a-z0-9]+(_(plus|minus|and)_[a-z0-9]+)+', lambda m: all(is_num(p) for p in m[0].split('_')[1::2])):
    art(sl, mcard([' '.join(tokens(sl.split('_')[1:]))], sl))
for sl in new(r'card_(\d+)_(hundreds|tens|ones|hours)'):
    _, n, u = sl.split('_')
    art(sl, mcard([f'{n} {UNIT1[u] if n == "1" else u}'], sl))
art('card_1_and_half_hours', mcard(wrap(words('m10b:card_1_and_half_hours').split(), 12), 'card_1_and_half_hours'))
for sl in new(r'card_(\d+)_(halves|thirds|quarters|fifths)'):
    _, n, u = sl.split('_')
    n, d = int(n), PARTS[u]
    art(sl, S(100, 180, 80), card([f'{n} {UNIT1[u] if n == 1 else u}'], 14, 22, 172, 74, col=CARDCOL[h(sl) % 6], size=30),
        frac_rect(d, min(n, d), 24, 112, 152, 54, col=BLUE, light=WHITE))
# data cards: one pet each, to sort into a graph
PET = {'cat': 'cat_sitting', 'dog': 'puppy'}
for sl in new(r'card_(cat|dog)_\d+'):
    _, a, i = sl.split('_')
    art(sl, S(100, 180, 64), R(40, 22, 120, 150, CARDCOL[(int(i) * 2 + (a == 'dog')) % 6], rx=12), thing(PET[a], 100, 97, .56))
art('card_hand_spans', S(100, 180, 70), R(24, 22, 152, 150, '#FFF6D8', rx=12), thing('hand_span', 100, 97, .66))
art('card_paces', S(100, 180, 70), R(24, 22, 152, 150, '#EAF6FF', rx=12),
    *[thing('foot_print', x, y, .3) for x, y in ((78, 140), (122, 112), (78, 84), (122, 56))])
art('card_plus_minus_equals', S(100, 170, 80), R(14, 46, 172, 112, WHITE, rx=12), tile_row(['+', '-', '='], y=70, hgt=64, gap=12, maxw=150))
art('card_question_weather', S(100, 180, 70), R(24, 22, 152, 150, '#EAF6FF', rx=12), text('?', 100, 78, 46, outline=True, fill=GOLD),
    thing('sun', 64, 128, .34), thing('cloud_rain', 136, 128, .34))
art('card_question_what_pet', S(100, 180, 70), R(24, 22, 152, 150, '#FFF0F5', rx=12), text('?', 100, 78, 46, outline=True, fill=ROSE),
    thing(PET['dog'], 64, 126, .36), thing(PET['cat'], 136, 126, .36))
art('card_same_amount', S(100, 170, 84), R(10, 40, 180, 120, WHITE, rx=12), frac_circle(4, 2, 52, 100, 34), frac_circle(2, 1, 148, 100, 34),
    text('=', 100, 110, 28))
for sl in new(r'cards_\d+(_\d+)+'):
    nums = sl.split('_')[1:]
    art(sl, S(100, 150, 84), tile_row(nums, y=70, hgt=64, cols=[WHITE] * len(nums)))
# compare two numbers: the sign, or a box for it
ASK_SIGN = {'compare_240_420', 'compare_580_508'}
for sl in new(r'compare_\d+_\d+'):
    a, b = (int(v) for v in sl.split('_')[1:])
    art(sl, sentence_card([str(a), None if sl in ASK_SIGN else '<>'[a > b], str(b)], '#FFF6D8'))
# expressions on cards
for sl in new(r'(sentence|sum)(_(\d+|plus|minus|times|div|eq|box))+', lambda m: 'box' in m[0].split('_') or 'eq' in m[0].split('_')):
    art(sl, sentence_card(tokens(sl.split('_')[1:])))
for sl in new(r'sum_\d+_\d+'):
    a, b = sl.split('_')[1:]
    art(sl, sumcard(f'{a} + {b}'))
art('double_25', card2('25 + 25 = 50', '50 % 2 = 25'))
art('double_400', card2('400 + 400 = 800', '1000 % 2 = 500'))
art('double_half_hundreds', card2('200 + 200 = 400', '600 % 2 = 300'))
art('fact_cards_15_20', card2('9 + 6 = 15', '20 - 8 = 12'))
art('fact_cards_quick', card2('9 + 6 = 15', '20 - 4 = 16'))
for sl in new(r'fact_family_\d+_\d+_\d+'):
    a, b, c = (int(v) for v in sl.split('_')[2:])
    if a + b == c:
        art(sl, card2(f'{a} + {b} = {c}', f'{c} - {b} = {a}'))
    else:
        art(sl, card2(f'{a} - {b} = {c}', f'{c} + {b} = {a}'))


def fact_triangle(a, b, c):
    o = S(100, 182, 84) + P('M100 30 L178 162 L22 162 Z', '#EEFBEA')
    for (x, y), v in zip(((100, 50), (48, 144), (152, 144)), (c, a, b)):
        o += C(x, y, 25, WHITE, 5) + text(str(v), x, y + 9, fit(str(v), 34, 24))
    return o + text('+  -', 100, 122, 22)


for sl in new(r'fact_triangle_\d+_\d+_\d+'):
    art(sl, fact_triangle(*(int(v) for v in sl.split('_')[2:])))


def split_number(top, parts, down=True):
    """A number card with arrows to (or from) its part cards."""
    o = S(100, 184, 84)
    ys = (22, 118) if down else (118, 22)
    o += card([top], 52, ys[0], 96, 60, col='#FFF6D8', size=34)
    n = len(parts)
    w = 72 if n == 2 else 56
    xs = [100 + (i - (n - 1) / 2) * (w + 18) for i in range(n)]
    for i, (x, p) in enumerate(zip(xs, parts)):
        o += card([p], x - w / 2, ys[1], w, 60, col=['#EAF6FF', '#EEFBEA', '#FFF0F5'][i % 3], size=30)
        a, b = (100 + (x - 100) * .3, 86), (x, 112)
        o += arrow(*a, *b, sw=5) if down else arrow(*b[::1][:1], 112, a[0], 88, sw=5)
    return o


for sl in new(r'place_value_\d+'):
    n = int(sl.split('_')[2])
    parts = [str(n // 100 * 100), str(n // 10 % 10 * 10), str(n % 10)] if n >= 100 else [str(n // 10 * 10), str(n % 10)]
    art(sl, split_number(str(n), parts))
for sl in new(r'place_value_cards_\d+(_\d+)+'):
    parts = sl.split('_')[3:]
    art(sl, split_number(str(sum(int(p) for p in parts)), parts, down=False))
# flard cards: hundreds, tens and ones cards side by side
for sl in new(r'flards(_\d+)+'):
    vals = sl.split('_')[1:]
    art(sl, S(100, 150, 84), tile_row(vals, y=70, hgt=60, cols=[Y if len(v) >= 3 else B if len(v) == 2 else G for v in vals]))
# number names
for sl in new(r'name_\d+'):
    art(sl, name_card(int_to_words(int(sl[5:])), CREAM))
# group headers for sorting: words from the slug, numbers as numerals
HEAD = {'greater': '#EEFBEA', 'more': '#EEFBEA', 'smaller': '#FFF0F5', 'less': '#FFF0F5', 'makes': '#EEFBEA', 'worth': '#EAF6FF'}
for sl in new(r'(greater|smaller|less|more)_than_([a-z]+|\d+)', lambda m: is_num(m[2])):
    w, _, n = sl.split('_')
    art(sl, sent(f'{w} than {num(n)}', HEAD[w]))
for sl in new(r'(makes|worth)_\d+'):
    w, n = sl.split('_')
    art(sl, sent(f'{w} {n}', HEAD[w]))
for sl in new(r'equals?_(to_)?([a-z]+|\d+)', lambda m: is_num(m[2])):
    art(sl, sentence_card(['=', str(num(sl.split('_')[-1]))], '#FFF6D8'))
art('more_than_cup', S(100, 182, 84), jug(.8, cx=44, by=172, hh=112, w=56), tile('>', 112, 96, 36, 36, col=G), thing('cup', 166, 140, .3))
art('less_than_cup', S(100, 182, 84), thing('spoon', 44, 120, .5), tile('<', 82, 92, 40, 40, col=PK), thing('cup', 150, 120, .5))
art('less_than_whole', S(100, 170, 84), frac_circle(4, 3, 58, 100, 48), tile('<', 114, 82, 36, 36, col=PK), text('1', 170, 114, 34))
alias('plus', 'sign_plus')
alias('minus', 'sign_minus')
alias('pattern_circles_squares', 'pattern_circle_square')
art('less', S(100, 172, 84), R(10, 50, 180, 100, WHITE, rx=12), *[C(30 + (i % 2) * 24, 88 + (i // 2) * 24 - (12 if i == 2 else 0), 9, RED, 4) for i in range(3)],
    tile('<', 80, 80, 40, 40, col=PK), *[C(144 + (i % 2) * 24, 76 + (i // 2) * 24, 9, BLUE, 4) for i in range(4)], C(156, 124, 9, BLUE, 4))
art('smaller', S(100, 176, 84), C(52, 132, 34, Y, 0), C(52, 132, 20, RED), C(136, 110, 50, BLUE))


def clouds(hi):
    """Three balls, biggest to smallest; the one asked for is bright."""
    o = S(100, 166, 90)
    for i, (x, r) in enumerate(((50, 40), (118, 28), (166, 18))):
        b = C(x, 156 - r, r, [RED, BLUE, GREEN][i])
        o += b if i == hi else f'<g opacity=".3">{b}</g>'
    return o


art('biggest', clouds(0))
art('smallest', clouds(2))
art('double', S(100, 176, 84), R(20, 56, 160, 88, WHITE, rx=14), P('M100 62 V138', None, 5),
    *[dot(x, y, 9) for cx in (60, 140) for x, y in ((cx - 18, 80), (cx + 18, 80), (cx - 18, 120), (cx + 18, 120))])
art('equal', S(100, 176, 90), *[C(36 + i * 64, 104, 28, CREAM, 4) + ''.join(C(36 + i * 64 + dx, 104 + dy, 8, RED, 3) for dx, dy in ((-10, -8), (10, -8), (0, 10))) for i in range(3)])
art('equal_parts', S(100, 176, 70), frac_circle(4, 0, 100, 100, 70, light=Y))
art('count_on_fingers', S(100, 180, 60), thing('hand', 100, 116, .72),
    *[C(40 + i * 30, 28, 12, TILES[i], 4) + text(str(i + 1), 40 + i * 30, 34, 15) for i in range(5)])


# money
def money(notes, coins):
    o = S(100, 180, 86)
    n = len(notes)
    if n <= 2:
        pts = [(100 - (18 if coins else 0), 100 + (i - (n - 1) / 2) * 72, 120 if coins else 130) for i in range(n)]
    elif n == 3:
        pts = [(100 - (24 if coins else 0), 44 + i * 56, 110) for i in range(n)]
    else:
        rows = -(-n // 2)
        pts = [(56 + (i % 2) * 88, 100 + (i // 2 - (rows - 1) / 2) * 52, 80) for i in range(n)]
    o += ''.join(note(v, x, y, w) for v, (x, y, w) in zip(notes, pts))
    if coins:
        cx, cy = (166, 100) if n <= 3 else (100, 100 + (-(-n // 2)) * 26 + 4)
        o += ''.join(coin(k, cx, cy, 22) for k in coins)
    return o


def money_slug(sl):
    p = sl.split('_')[1:]
    notes, coins, i = [], [], 0
    while i < len(p):
        t = p[i]
        d = t.lstrip('r')
        if t == 'coin':
            coins.append('r' + p[i + 1].lstrip('r'))
            i += 2
            continue
        if d.isdigit():
            notes.append(int(d))
        elif i + 1 < len(p) and p[i + 1].lstrip('r').isdigit():  # five_200
            notes += [int(p[i + 1].lstrip('r'))] * num(t)
            i += 1
        else:  # r10_six
            notes += [notes.pop()] * num(t)
        i += 1
    return notes, coins


for sl in new(r'notes?_[a-z0-9_]+', lambda m: all(t == 'coin' or t.lstrip('r').isdigit() or is_num(t) for t in m[0].split('_')[1:])):
    art(sl, money(*money_slug(sl)))
for sl in new(r'price_r\d+'):
    art(sl, S(100, 160, 70), price_tag(f'R{sl[7:]}'))
# number cards and tracks
art('number_cards', S(100, 150, 84), tile_row(['1', '2', '3', '4', '5'], y=70, hgt=60))
for sl in new(r'number_cards(_([a-z]+|\d+))+', lambda m: all(is_num(t) for t in m[0].split('_')[2:])):
    art(sl, S(100, 150, 84), tile_row([str(num(t)) for t in sl.split('_')[2:]], y=70, hgt=60))
art('number_cards_line', S(100, 150, 84), tile_row(['14', '23', '32', '41'], y=70, hgt=60))
art('numerals_eleven_to_fifteen', S(100, 150, 84), tile_row([str(v) for v in range(11, 16)], y=70, hgt=56))
art('number_track_twenty_to_thirty', track(list(range(20, 31))))


def chart(start, rows, hl):
    """The right half of a hundred chart from start (ten to a row): the
    first row and the tens column are written in, the tens to count are
    yellow. The dashed left edge shows the chart goes on."""
    o = S(100, 188, 90)
    cw, ch = 42.5, 166 / rows
    x0, y0 = 20, 12
    o += R(x0, y0, 170, 166, WHITE, rx=6, sw=0)
    items = []
    for r in range(rows):
        for c in range(4):
            v = start + 6 + r * 10 + c
            if v in hl:
                o += P(f'M{x0 + c * cw + ch / 2:.1f} {y0 + (r + .5) * ch:.1f} h{cw - ch:.1f}', None, round(ch - 3, 1), f'stroke="{Y}"')
            if r == 0 or c == 3:
                items.append((str(v), round(x0 + (c + .5) * cw, 1), round(y0 + r * ch + ch / 2 + 4.6, 1)))
    o += P(''.join(f'M{x0 + c * cw} {y0} V{y0 + 166}' for c in range(1, 4)) + ''.join(f'M{x0} {y0 + r * ch:.1f} H{x0 + 170}' for r in range(1, rows)), None, 2)
    o += P(f'M{x0} {y0} H{x0 + 164} Q{x0 + 170} {y0} {x0 + 170} {y0 + 6} V{y0 + 160} Q{x0 + 170} {y0 + 166} {x0 + 164} {y0 + 166} H{x0}', None, 6)
    o += P(f'M{x0} {y0} V{y0 + 166}', None, 4, 'stroke-dasharray="6 8"')
    return o + texts(items, 12 if rows < 10 else 11, sw=2.4)


art('number_chart_101_180', chart(101, 8, set(range(110, 181, 10))))
art('number_chart_to_200', chart(101, 10, {150, 160, 170}))


def times_chart(a, b, hi=7):
    """Two times tables side by side, the row hi in yellow."""
    o = S(100, 194, 80) + R(28, 2, 144, 192, WHITE, rx=8)
    top, rh = 14, 15.6
    o += P(f'M36 {top + rh * (hi + .5):.1f} H164', None, round(rh - 2, 1), f'stroke="{Y}"')
    o += P(f'M100 2 V194 M28 {top + rh:.1f} H172', None, 4)
    items = []
    for i in range(11):
        yb = round(top + rh * i + rh / 2 + 4.2, 1)
        items += [(f'* {a}', 64, yb), (f'* {b}', 136, yb)] if i == 0 else [(str(a * i), 64, yb), (str(b * i), 136, yb)]
    return o + texts(items, 12, sw=2.4)


for sl in new(r'times_\d+_\d+_chart'):
    a, b = (int(v) for v in sl.split('_')[1:3])
    art(sl, times_chart(a, b))
# number patterns: three numbers and a box for the next one
for sl in new(r'pattern(_\d+){3,}'):
    art(sl, S(100, 150, 84), tile_row(sl.split('_')[1:] + [''], y=72, hgt=56))


def num_strip(vals):
    n = len(vals)
    w = 180 / n
    o = S(100, 146, 90) + R(10, 70, 180, 56, '#FFFDF3', rx=10)
    o += P(''.join(f'M{10 + w * i:.1f} 70 V126' for i in range(1, n)), None, 4)
    sz = min(fit(v, w - 18, 26) for v in vals)
    return o + texts([(v, round(10 + w * (i + .5), 1), round(98 + sz * .36, 1)) for i, v in enumerate(vals)], sz)


for sl in new(r'strip(_\d+){3,}'):
    art(sl, num_strip(sl.split('_')[1:]))
for sl in new(r'strip_(one|two|three|four)_(third|fifth|quarter)s?_coloured'):
    k, u = sl.split('_')[1:3]
    art(sl, S(100, 160, 80), frac_rect(PARTS[u.rstrip('s') + 's'], num(k), 18, 64, 164, 72, col=BLUE, light=WHITE))
for sl in new(r'strip_(thirds|fifths|quarters|halves)'):
    art(sl, S(100, 160, 80), frac_rect(PARTS[sl[6:]], 0, 18, 64, 164, 72, col=BLUE, light=Y))
for sl in new(r'pair_\d+_\d+'):
    a, b = sl.split('_')[1:]
    art(sl, sent(words('t06:pair').format(a=a, b=b), '#FFF6D8'))


# ------------------------------------------------------------ number lines
def lay(vals, lo, hi, stag, hl=()):
    """Biggest label size (and the line's ends) at which the labels of
    vals sit apart, in one row or (stag) two alternating rows."""
    labs = [str(v) for v in vals]
    k = 2 if stag else 1
    sz = 15.0
    while sz >= (9 if stag else 11):
        ws = [width(l, sz, sw=2.6) + (16 if v in hl else 0) for l, v in zip(labs, vals)]
        a = max(16, ws[0] / 2 + 9) if vals[0] == lo else 16
        b = 200 - (max(16, ws[-1] / 2 + 9) if vals[-1] == hi else 16)
        X = lambda v: a + (b - a) * (v - lo) / (hi - lo)
        if all(X(vals[i + k]) - X(vals[i]) >= (ws[i] + ws[i + k]) / 2 + 4 for i in range(len(vals) - k)):
            return sz, a, b
        sz -= .5
    return None


def numline(lo, hi, unit, labels=None, hops=(), hl=(), start=None, y=116):
    """A number line lo..hi with a tick every unit; labels under some
    ticks (two rows when crowded); hops are red jumps (a, b, word)."""
    ticks = list(range(lo, hi + 1, unit))
    labels = sorted(set(labels if labels is not None else ticks))
    stag, box = False, True
    got = lay(labels, lo, hi, False, hl)
    if not got and hl:  # no room for the yellow box: a red label instead
        got = lay(labels, lo, hi, False)
        box = not got
    if not got:
        stag = True
        got = lay(labels, lo, hi, True, hl) or (9, 16, 184)
    sz, a, b = got
    X = lambda v: round(a + (b - a) * (v - lo) / (hi - lo), 1)
    o = S(100, 188, 90) + P(f'M{a - 10:.1f} {y} H{b + 10:.1f}', None, 5)
    if set(ticks) - set(labels):
        o += P(''.join(f'M{X(v)} {y - 6} V{y + 6}' for v in ticks if v not in labels), None, 3)
    o += P(''.join(f'M{X(v)} {y - 9} V{y + 9}' for v in labels), None, 4)
    items = []
    for i, v in enumerate(labels):
        base = round(y + 19 + sz * .72 + (i % 2 if stag else 0) * (sz + 8), 1)
        if v in hl and not box:
            o += text(str(v), X(v), base, sz, col=RED, sw=2.6)
            continue
        if v in hl:
            w = width(str(v), sz, sw=2.6)
            o += R(round(X(v) - w / 2 - 8, 1), round(base - sz * .72 - 7, 1), round(w + 16, 1), round(sz * .72 + 14, 1), Y, rx=6, sw=0)
        items.append((str(v), X(v), base))
    o += texts(items, sz, sw=2.6)
    if start is not None:
        o += dot(X(start), y, 7, RED)
    for p, q, wd in hops:
        xa, xb = X(p), X(q)
        lift = min(54, 8 + abs(xb - xa) * .45)
        mid = round((xa + xb) / 2, 1)
        o += P(f'M{xa} {y - 8} Q{mid} {round(y - 8 - 2 * lift, 1)} {xb} {y - 8}', None, 4, f'stroke="{RED}"')
        d = 1 if xb > xa else -1
        o += P(f'M{round(xb - d * 8, 1)} {y - 16} L{xb} {y - 8} L{round(xb - d * 10, 1)} {y - 5}', None, 4, f'stroke="{RED}"')
        if wd:
            o += text(wd, mid, round(y - 14 - lift, 1), max(10, min(15, fit(wd, abs(xb - xa) - 3, 15))), col=RED, sw=3)
    return o


def range_line(lo, hi, hl=(), hops=(), start=None):
    span = hi - lo
    u = next(u for u in (1, 2, 5, 10, 20, 50, 100) if span / u <= 25)
    for stag in (False, True):
        for L in [v for v in (1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500) if v % u == 0 and v <= span]:
            labs = sorted({v for v in range(lo, hi + 1, u) if v % L == 0} | {lo, hi} | set(hl))
            if (not stag or len(labs) <= 6) and lay(labs, lo, hi, stag, hl):
                return numline(lo, hi, u, labs, hops, hl, start)
    return numline(lo, hi, u, [lo, hi], hops, hl, start)


def jump_line(a, parts, back=False):
    pts = [a]
    for p in parts:
        pts.append(pts[-1] - p if back else pts[-1] + p)
    lo, hi = min(pts), max(pts)
    span = max(hi - lo, 1)
    u = next(u for u in (1, 5, 10, 50, 100) if span / u <= 20)
    lo2 = max(0, (lo - u) // u * u)
    hi2 = -(-(hi + u) // u) * u
    while (hi2 - lo2) // u < 7:
        lo2, hi2 = max(0, lo2 - u), hi2 + u
    sign = '-' if back else '+'
    st = -1 if back else 1
    hops = []
    for p, q, n in zip(pts, pts[1:], parts):
        if len(parts) == 1 and n <= 10 and u == 1:
            hops += [(p + st * i, p + st * (i + 1), None) for i in range(n)]
        elif len(parts) == 1 and n % 10 == 0 and 10 < n <= 50:
            hops += [(p + st * 10 * i, p + st * 10 * (i + 1), f'{sign}10') for i in range(n // 10)]
        else:
            hops.append((p, q, f'{sign}{n}'))
    ticks = list(range(lo2, hi2 + 1, u))
    labs = pts
    for cand in (ticks, [v for v in ticks if v % (5 * u) == 0], [v for v in ticks if v % (10 * u) == 0]):
        c = sorted(set(cand) | set(pts))
        if lay(c, lo2, hi2, False):
            labs = c
            break
    return numline(lo2, hi2, u, sorted(set(labs) | set(pts)), hops, hl=[pts[-1]], start=a)


for sl in new(r'number_line_\d+_(jump|back|on)(_\d+)+'):
    p = sl.split('_')
    art(sl, jump_line(int(p[2]), [int(v) for v in p[4:]], p[3] == 'back'))
for sl in new(r'number_line_(\d+)_(\d+)', lambda m: int(m[2]) > int(m[1])):
    a, b = (int(v) for v in sl.split('_')[2:])
    if b - a < 5:  # where a number sits: the ten it is in
        art(sl, range_line(b - 10, b, hl=[a]))
    elif b - a in (20, 30) and a % 10:  # count on in tens
        k = (b - a) // 10
        art(sl, numline(a - 3, b + 3, 1, [a + 10 * i for i in range(k + 1)], [(a + 10 * i, a + 10 * i + 10, '+10') for i in range(k)], hl=[b], start=a))
    else:
        art(sl, range_line(a, b))
for sl in new(r'number_line_([a-z]+)_to_([a-z]+)', lambda m: is_num(m[1]) and is_num(m[2])):
    a, b = (num(v) for v in sl.split('_')[2::2])
    art(sl, range_line(a, b))
art('number_line_fifties_550_700', numline(500, 750, 50, None, [(v, v + 50, None) for v in range(550, 700, 50)], hl=[700], start=550))
art('number_line_hundreds_1000', numline(0, 1000, 100, list(range(0, 1001, 200)), [(v, v + 100, None) for v in range(0, 1000, 100)]))
art('number_line_tens_to_200', numline(100, 200, 10, None, [(v, v + 10, None) for v in range(100, 200, 10)]))
art('number_line_jumps_10_to_16', numline(10, 16, 1, None, [(v, v + 1, None) for v in range(10, 16)], hl=[16], start=10))
art('number_line_nine_jump_two', numline(7, 13, 1, None, [(9, 10, None), (10, 11, None)], hl=[11], start=9))
art('number_pattern_twos', numline(0, 10, 1, None, [(v, v + 2, None) for v in range(0, 10, 2)], start=0))
for sl in new(r'line_ten_jump_([a-z]+)', lambda m: is_num(m[1])):
    n = num(sl.split('_')[3])
    art(sl, numline(9, 11 + n, 1, None, [(10 + i, 11 + i, None) for i in range(n)], hl=[10 + n], start=10))
for sl in new(r'jump_\d+'):
    n = int(sl[5:])
    art(sl, S(100, 166, 80), P('M20 140 H180', None, 5), P('M40 132 V148 M160 132 V148', None, 4),
        P('M40 130 Q100 40 160 130', None, 6, f'stroke="{RED}"'), P('M148 116 L160 130 L166 112', None, 6, f'stroke="{RED}"'),
        text(f'+{n}', 100, 66, 28, col=RED, sw=4))


# lines for patterns
def line_of(kind, y=100, x0=24, x1=176, col=BLUE, sw=8):
    if kind == 'straight':
        d = f'M{x0} {y} H{x1}'
    else:
        st = (x1 - x0) / 8
        q = 'Q' if kind == 'wavy' else 'L'
        d = f'M{x0} {y}' + ''.join(f' {q}{x0 + st * (2 * i + 1):.1f} {y - 22 * (1 if i % 2 == 0 else -1)} {"" if q == "Q" else "L"}{x0 + st * (2 * i + 2):.1f} {y}' for i in range(4))
    return P(d, None, sw + 6) + P(d, None, sw, f'stroke="{col}"')


for k, col in (('straight', BLUE), ('wavy', GREEN), ('zigzag', RED)):
    art('line_' + k, S(100, 160, 84), R(10, 56, 180, 88, WHITE, rx=12), line_of(k, col=col))
art('pattern_wavy_lines', S(100, 186, 84), R(10, 20, 180, 160, WHITE, rx=12), *[line_of('wavy', y, col=c, sw=5) for y, c in ((56, BLUE), (100, GREEN), (144, BLUE))])
art('pattern_zigzag_lines', S(100, 186, 84), R(10, 20, 180, 160, WHITE, rx=12), *[line_of('zigzag', y, col=c, sw=5) for y, c in ((56, RED), (100, GOLD), (144, RED))])
art('pattern_dotted_lines', S(100, 186, 84), R(10, 20, 180, 160, WHITE, rx=12), *[P(f'M30 {y} H170', None, 8, f'stroke-dasharray="{d}"') for y, d in ((52, '1 16'), (84, '14 12'), (116, '1 16'), (148, '14 12'))])
art('pattern_abab_lines', S(100, 166, 84), R(10, 50, 180, 100, WHITE, rx=12),
    *[P(f'M{30 + i * 20} 72 V128', None, 6, f'stroke="{BLUE}"') if i % 2 == 0 else
      P(f'M{24 + i * 20} 72 L{36 + i * 20} 86 L{24 + i * 20} 100 L{36 + i * 20} 114 L{24 + i * 20} 128', None, 5, f'stroke="{RED}"') for i in range(8)])


# ------------------------------------------------------------ shape patterns
def heart(x, y, r, col=RED):
    return P(f'M{x} {y + r:.1f} C{x - r * 1.6:.1f} {y - r * .2:.1f} {x - r * .8:.1f} {y - r * 1.3:.1f} {x} {y - r * .45:.1f} '
             f'C{x + r * .8:.1f} {y - r * 1.3:.1f} {x + r * 1.6:.1f} {y - r * .2:.1f} {x} {y + r:.1f} Z', col, 4)


def sunny(x, y, r):
    return P(''.join(f'M{x + r * 1.05 * math.cos(a):.1f} {y + r * 1.05 * math.sin(a):.1f} L{x + r * 1.45 * math.cos(a):.1f} {y + r * 1.45 * math.sin(a):.1f}'
                     for a in (i * math.pi / 4 for i in range(8))), None, 3) + C(x, y, round(r * .8, 1), GOLD, 4)


def row(items, y=100, r=None, box=None):
    """A row of small shapes: items are (kind, colour); kind 'h' heart,
    'sun' sun, else as t06.sh. box=(i, j) rings items i..j-1."""
    n = len(items)
    gap = 176 / n
    r = r or min(16, gap * .38)
    o = ''
    if box:
        i, j = box
        o += R(round(12 + gap * i + 1, 1), round(y - r - 12, 1), round(gap * (j - i) - 4, 1), round(2 * r + 24, 1), Y, rx=10, sw=4, extra='stroke-dasharray="8 7"')
    for i, (k, col) in enumerate(items):
        x = round(12 + gap * (i + .5), 1)
        o += heart(x, y, r, col) if k == 'h' else sunny(x, y, r) if k == 'sun' else sh(k, x, y, r, col)
    return o


def strip_of(*parts, y=100, hh=70, col='#FFFDF3'):
    return S(100, y + hh / 2 + 16, 90) + R(6, round(y - hh / 2, 1), 188, hh, col, rx=12) + ''.join(parts)


ST, MO, HE, SU = ('star', GOLD), ('moon', MOONY), ('h', RED), ('sun', GOLD)
art('pattern_ab_shapes', strip_of(row([('c', RED), ('s', BLUE)] * 3)))
art('pattern_abab_shapes', strip_of(row([('t', GREEN), ('star', GOLD)] * 3)))
art('pattern_abc_blocks', strip_of(row([('s', RED), ('s', BLUE), ('s', GREEN)] * 2)))
art('pattern_aab_beads', S(100, 136, 90), beads([RED, RED, BLUE] * 3))
art('pattern_random_beads', S(100, 136, 90), beads([GOLD, RED, BLUE, BLUE, GREEN, RED, PURPLE, GOLD, GOLD]))
art('pattern_random_shapes', strip_of(row([('t', RED), ('c', BLUE), ('c', GREEN), ('star', GOLD), ('s', RED), ('t', PURPLE), ('c', GOLD)], r=11)))
art('pattern_random', strip_of(row([('s', GREEN), ('star', GOLD), ('t', BLUE), ('t', BLUE), ('c', RED), ('s', PURPLE)])))
art('pattern_repeating_ab', strip_of(row([ST, MO] * 3)))
art('pattern_red_blue', strip_of(row([('s', RED), ('s', BLUE)] * 3)))
art('pattern_red_blue_green', strip_of(row([('s', RED), ('s', BLUE), ('s', GREEN)] * 2)))
art('pattern_repeat_correct', strip_of(row([('t', GREEN), ('c', RED), ('c', RED)] * 2 + [('t', GREEN), ('c', RED)], r=10)))
art('pattern_repeat_broken', strip_of(row([('t', GREEN), ('c', RED), ('c', RED), ('t', GREEN), ('c', RED), ('t', GREEN), ('t', GREEN), ('c', RED)], r=10)))
art('pattern_star_heart', strip_of(row([ST, HE] * 3)))
art('pattern_copy_correct', S(100, 156, 90), R(14, 60, 172, 80, '#E8D2A6', rx=10), row([ST, HE] * 3, r=11))
art('pattern_core_three_shapes', strip_of(row([('s', BLUE), ('c', RED), ('c', RED)] * 3, r=8.5, box=(0, 3)), hh=80))
art('pattern_unit_star_star_moon', strip_of(row([ST, ST, MO] * 3, r=8.5, box=(0, 3)), hh=80))
art('pattern_star_star_moon_3', strip_of(row([ST, ST, MO] * 3, r=9)))
art('pattern_sun_moon_moon', strip_of(row([SU, MO, MO] * 2, r=12)))
art('pattern_triangle_circle_row', strip_of(row([('t', GREEN), ('c', RED)] * 4, r=10)))
art('pattern_triangles', strip_of(row([('t', BLUE), ('t', GOLD)] * 4, r=10)))
art('pattern_growing_dots', S(100, 176, 90), R(6, 40, 188, 120, '#FFFDF3', rx=12),
    *[C(32 + i * 46, 136 - j * 22, 8, RED, 3) for i in range(4) for j in range(i + 1)])
def ball(x, y, r=13):
    return C(x, y, r, RED, 4) + P(f'M{x - r} {y} Q{x} {y + r * .7} {x + r} {y}', None, 3)


def box(x, y, r=13):
    return R(x - r, y - r * .8, 2 * r, r * 1.8, TAN, rx=2, sw=4) + P(f'M{x - r} {y - r * .25} H{x + r} M{x} {y - r * .8} V{y - r * .25}', None, 3)


art('pattern_ball_box_box', strip_of(*[(ball if i % 3 == 0 else box)(round(12 + 176 / 6 * (i + .5), 1), 100, 11) for i in range(6)]))
CLAP, STAMP = lambda x: thing('child_clapping', x, 100, .44), lambda x: thing('foot_print', x, 112, .4)
art('pattern_clap_clap_stamp', S(100, 178, 90), CLAP(36), CLAP(100), STAMP(164))
art('pattern_clap_stamp_stamp', S(100, 178, 90), CLAP(36), STAMP(100), STAMP(164))


# road signs
def post(*parts):
    return S(100, 186, 40) + R(94, 110, 12, 74, GREY, rx=3) + ''.join(parts)


art('sign_round', post(C(100, 74, 56, BLUE), P('M72 74 H122 M106 56 L124 74 L106 92', None, 10, f'stroke="{WHITE}"')))
art('sign_stop_octagon', post(P('M77 18 L123 18 L156 51 L156 97 L123 130 L77 130 L44 97 L44 51 Z', RED),
                              text('STOP', 100, 86, fit('STOP', 90, 28), col=WHITE, sw=5)))
art('sign_yield_triangle', post(P('M30 22 L170 22 L100 140 Z', WHITE), P('M54 37 L146 37 L100 116 Z', None, 10, f'stroke="{RED}"')))
