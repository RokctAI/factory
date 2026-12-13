# The Grades R-3 maths activity packs (lessons #291-#294): number cards,
# number lines, place value, fractions, money, time, measuring, patterns,
# data, position and the tutor's "catch the mistake" pictures.
#
# Most of these slugs describe their own picture ("apples_8_circled_2",
# "number_line_52_back_20", "cup_on_plate"), so the drawings are made by
# reading the slug: families first, then a small composer that puts the
# named things together (counts, colours, sizes, positions). A slug that
# nothing here can read is left undrawn, never drawn with a stand-in, and
# shows up in the build's missing list.
import re
from sk import *
from mkit import *
from content import pack
import content
import lib
from numwords import U
from g_shapes import clock_pic, shp
from t04 import sent
from t05 import nline, track
from t06 import pat, sh

NW = dict(U)
NW.update({'zero': 0, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16,
           'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50,
           'hundred': 100})
COL = {'red': RED, 'blue': BLUE, 'green': DGREEN, 'yellow': GOLD, 'white': WHITE, 'black': INK, 'orange': ORANGE,
       'brown': BROWN, 'pink': ROSE, 'purple': PURPLE, 'grey': '#9AA3B2'}
SIZE = {'tiny': .22, 'small': .3, 'short': .34, 'thin': .34, 'narrow': .34, 'medium': .45, 'big': .62, 'long': .62,
        'tall': .62, 'wide': .62, 'huge': .78, 'large': .62}
OPS = {'plus': '+', 'minus': '-', 'times': 'x', 'x': 'x', 'div': '÷', 'eq': '=', 'box': '?', 'and': '+'}
FR = {'half': 2, 'halves': 2, 'third': 3, 'thirds': 3, 'quarter': 4, 'quarters': 4, 'fifth': 5, 'fifths': 5,
      'sixth': 6, 'sixths': 6, 'eighth': 8, 'eighths': 8}
lib.READ = set()
TODO = [s for s in sorted(content.SLUGS) if s not in lib.ALL and s not in lib.ALIAS]


def num(w):
    if w is None:
        return None
    if w.isdigit():
        return int(w)
    return NW.get(w)


def drawn(w):
    """The drawing a word names: its own, an alias's, or its singular's."""
    for c in (w, w[:-1] if w.endswith('s') else None, w[:-2] if w.endswith('es') else None,
              w[:-3] + 'y' if w.endswith('ies') else None):
        if not c:
            continue
        c = lib.ALIAS.get(c, c)
        if c in lib.ALL or c in lib.SAMPLES:
            return c
    return None


def tint(body_svg, col):
    """A drawing recoloured: its commonest fill becomes col."""
    fills = re.findall(r'fill="(#[0-9A-Fa-f]{6})"', body_svg)
    fills = [f for f in fills if f.upper() not in (INK.upper(), '#FFFFFF')]
    if not fills:
        return body_svg
    top = max(set(fills), key=fills.count)
    return body_svg.replace(f'fill="{top}"', f'fill="{col}"')


def obj(slug, x, y, s, col=None):
    if slug == '@counter':
        return C(x, y, 70 * s, col or RED, 4)
    b = body(slug)
    if col:
        b = tint(b, col)
    return g(x - 100 * s, y - 100 * s, s, b)


def card_of(t, col=None):
    col = col or ['#FFF6D8', '#EAF6FF', '#EEFBEA', '#FFF0F5'][h(t) % 4]
    if '÷' in t:
        # the stroked font has no ÷: two dots and a bar in its place
        l, r = t.split('÷', 1)
        l, r = l.strip(), r.strip()
        sz = min(fit(l + ' x ' + r, 140, 30), 30)
        wl, wr = width(l, sz), width(r, sz)
        gap = sz * .9
        x0 = 100 - (wl + wr + gap * 2) / 2
        cx = x0 + wl + gap
        return (S(100, 158, 80) + R(14, 55, 172, 90, col, rx=12) + text(l, x0 + wl / 2, 100 + sz / 2, sz) + P(f'M{cx - sz * .35:.1f} 100 H{cx + sz * .35:.1f}', None, 4)
                + C(round(cx, 1), round(100 - sz * .3, 1), 3, INK, 0) + C(round(cx, 1), round(100 + sz * .3, 1), 3, INK, 0) + text(r, cx + gap + wr / 2, 100 + sz / 2, sz))
    return sent(t, col)


def cards(vals, y=100, hgt=64):
    return S(100, y + hgt / 2 + 16, 84) + tile_row([str(v) for v in vals], y=y - hgt / 2, hgt=hgt, cols=[WHITE] * len(vals))


def many(slug, n, col=None, cross=0, ring=0, groups=None, y=104):
    """n of a drawing in a neat grid; cross the last `cross`, ring the
    first `ring`, or split into `groups` (a list of sizes) side by side."""
    if groups:
        o = S(100, 186, 90)
        gw = 184 / len(groups)
        for gi, k in enumerate(groups):
            cols_ = max(1, min(k, 3 if k > 4 else 2))
            rows_ = -(-k // cols_) if k else 1
            cw, ch = (gw - 12) / cols_, 150 / max(rows_, 1)
            s = min(cw, ch) / 200 * 1.1
            x0 = 8 + gi * gw
            o += R(round(x0 + 3, 1), 26, round(gw - 6, 1), 152, WHITE, rx=14, sw=4)
            for i in range(k):
                r_, c_ = divmod(i, cols_)
                o += obj(slug, x0 + 6 + cw * (c_ + .5), 30 + ch * (r_ + .5) + (150 - ch * rows_) / 2, s, col)
        return o
    n = max(1, n)
    cols_ = n if n <= 5 else (5 if n <= 10 else (6 if n <= 18 else 10))
    rows_ = -(-n // cols_)
    cw, ch = 184 / cols_, 160 / rows_
    s = min(cw, ch) / 200 * 1.1
    o = S(100, 186, 90)
    if ring:
        rr = ring if ring <= cols_ else cols_
        o += R(8, round(y - 80 + 2, 1), round(cw * rr, 1), round(ch - 4, 1), None, rx=18, sw=5, extra=f'stroke="{RED}"')
    for i in range(n):
        r_, c_ = divmod(i, cols_)
        cx, cy = 8 + cw * (c_ + .5), y - 80 + ch * (r_ + .5)
        o += obj(slug, cx, cy, s, col)
        if i >= n - cross:
            o += cross_(cx, cy, min(cw, ch) * .4)
    return o


def cross_(cx, cy, r):
    return P(f'M{cx - r:.1f} {cy - r:.1f} L{cx + r:.1f} {cy + r:.1f} M{cx + r:.1f} {cy - r:.1f} L{cx - r:.1f} {cy + r:.1f}', None, 6, f'stroke="{RED}"')


def frac(shape, n, k, unequal=False):
    o = S(100, 182, 80)
    if shape == 'circle' and unequal:
        cuts = [0, 70, 200, 260, 360][:max(3, n + 1)] + [360]
        cuts = sorted(set(cuts))
        out = o + C(100, 100, 70, WHITE, 5)
        for a in cuts[:-1]:
            out += P(f'M100 100 L{100 + 70 * math.cos(math.radians(a - 90)):.1f} {100 + 70 * math.sin(math.radians(a - 90)):.1f}', None, 5)
        return out
    if shape == 'circle':
        return o + frac_circle(n, k)
    if shape == 'square':
        return o + frac_rect(n, k, 40, 30, 120, 120, col=BLUE, light=WHITE)
    if shape == 'strip':
        return o + frac_rect(n, k, 14, 80, 172, 40, col=DGREEN, light=WHITE)
    if shape == 'flag':
        return o + P('M40 186 V24', None, 6) + frac_rect(n, k, 44, 26, 120, 80, col=RED, light=WHITE)
    if shape == 'hexagon':
        out = o
        for i in range(6):
            a1, a2 = math.radians(60 * i - 90), math.radians(60 * i - 30)
            out += P(f'M100 100 L{100 + 76 * math.cos(a1):.1f} {100 + 76 * math.sin(a1):.1f} L{100 + 76 * math.cos(a2):.1f} {100 + 76 * math.sin(a2):.1f} Z',
                     GOLD if i < k * 6 // n else WHITE, 4)
        return out
    if shape == 'triangle':
        return o + P('M100 30 L100 170 L20 170 Z', GOLD, 5) + P('M100 30 L180 170 L100 170 Z', WHITE, 5)
    if unequal:
        ws = [1, 2.2, 1.4, 3, 1.8, 2.6][:max(2, n)]
        x, out = 20, o
        for i, w_ in enumerate(ws):
            ww = 160 * w_ / sum(ws)
            out += R(round(x, 1), 60, round(ww, 1), 80, BROWN if i < k else '#C98B4E', sw=5)
            x += ww
        return out
    return o + frac_rect(n, k, 20, 50, 160, 90, col=BROWN, light='#C98B4E')


def fr_of(tokens):
    """(n, k) from 'one_third', 'three_quarters', '2_fifths', 'thirds'."""
    for i, t in enumerate(tokens):
        if t in FR:
            n = FR[t]
            k = num(tokens[i - 1]) if i else None
            if k is None:
                k = 1 if not t.endswith('s') else n
            return n, k
    return None


def tutor_with(inner):
    return S(100, 186, 90) + thing('tutor', 44, 120, .46) + g(84, 40, .56, inner) + badge_cross(172, 30)


def nl_pic(sl):
    p = sl.split('_')[2:]
    a = [num(x) for x in p]
    if p and p[0] in ('zero', 'one') and len(p) >= 3 and p[1] == 'to':
        lo, hi = num(p[0]), num(p[2])
        if lo is None or hi is None:
            return None
        step = 1 if hi - lo <= 10 else (5 if hi - lo <= 25 else 10)
        return nline(list(range(lo, hi + 1, step)))
    if len(p) == 2 and None not in a:
        lo, hi = a
        n = hi - lo
        step = next(s for s in (1, 2, 5, 10, 25, 50, 100, 200) if n / s <= 10)
        return nline(list(range(lo, hi + 1, step)))
    if len(p) >= 3 and a[0] is not None and p[1] in ('jump', 'back', 'on'):
        start = a[0]
        js = [num(x) for x in p[2:]]
        if None in js:
            return None
        sign = -1 if p[1] == 'back' else 1
        pts = [start]
        for j in js:
            pts.append(pts[-1] + sign * j)
        labs = sorted(set(pts))
        idx = {v: i for i, v in enumerate(labs)}
        jumps = [(min(idx[pts[i]], idx[pts[i + 1]]), max(idx[pts[i]], idx[pts[i + 1]])) for i in range(len(js))]
        labs_shown = [labs[0]] + [''] * (len(labs) - 2) + [labs[-1]] if len(labs) > 2 else labs
        labs_shown = [str(v) for v in labs]
        return nline(labs_shown, jumps=jumps, hl=idx[pts[-1]])
    return None


def base_ten(hn, tn, on):
    """Hundreds flats, tens rods and ones cubes, centred, as big as fit."""
    u = min(14, 176 / max(1, hn * 10.8 + tn * 1.4 + (-(-on // 3)) * 1.4 + .1)) if hn else min(16, 176 / max(1, tn * 1.4 + (-(-on // 3)) * 1.4 + 1))
    w = hn * u * 10.8 + tn * u * 1.4 + (-(-on // 3)) * u * 1.4 + (u if on and (hn or tn) else 0)
    x = 100 - w / 2
    by = 168
    o = S(100, 184, 90)
    for _ in range(hn):
        o += R(round(x, 1), round(by - 10 * u, 1), round(10 * u, 1), round(10 * u, 1), GOLD, sw=3)
        o += P(''.join(f'M{x + u * i:.1f} {by - 10 * u:.1f} V{by} M{x:.1f} {by - u * i:.1f} H{x + 10 * u:.1f} ' for i in range(1, 10)), None, 1)
        x += u * 10.8
    for _ in range(tn):
        o += R(round(x, 1), round(by - 10 * u, 1), round(u, 1), round(10 * u, 1), BLUE, sw=3)
        x += u * 1.4
    x += u if on and (hn or tn) else 0
    for i in range(on):
        o += R(round(x + (i // 3) * u * 1.4, 1), round(by - u - (i % 3) * u * 1.3, 1), round(u, 1), round(u, 1), RED, sw=3)
    return o


def calc(tokens):
    out = []
    for t in tokens:
        if t in OPS:
            out.append(OPS[t])
        elif num(t) is not None:
            out.append(str(num(t)))
        else:
            return None
    if '=' not in out and len(out) >= 4:
        out.insert(-1, '=')
    return ' '.join(out)


WORDY = {'than', 'not', 'no', 'does', 'more', 'less', 'same', 'equal', 'first', 'last', 'to', 'next', 'in', 'on', 'short', 'long', 'big', 'small'}
PARTS = {'beaks', 'wings', 'spots', 'face', 'eyes', 'ears', 'hands', 'legs', 'feet', 'wheels', 'claws', 'buttons', 'stripes', 'roof', 'faces', 'sides', 'corners'}
HOLDERS = {'plate', 'bag', 'box', 'jar', 'basket', 'tray', 'bucket', 'cup', 'lunchbox', 'glass_jar', 'bowl', 'tin', 'pot'}
JOIN = {'and', 'or', 'vs'}
STOP = {'at', 'path', 'makes', 'pattern', 'down', 'up', 'ground', 'ones', 'one', 'tens', 'full', 'equal', 'same',
        'wrong', 'different', 'more', 'less', 'than', 'is', 'are', 'it', 'on', 'top', 'view', 'for'}


def text_card(d):
    """True for a drawing that is printed words (a word or letter card)."""
    b = lib.ALL.get(d, '')
    return d.startswith(('word_', 'letter', 'numeral_', 'card_', 'sound_', 'ending_', 'blend_')) or b.count('class="w"') >= 1 and b.count('<path') < 8


PREP = {'on': 'on', 'under': 'under', 'in': 'in', 'inside': 'in', 'behind': 'behind', 'next': 'next', 'left': 'left',
        'right': 'right', 'above': 'above', 'below': 'below', 'front': 'in_front', 'top': 'on', 'over': 'over', 'beside': 'next'}


def compose(sl):
    """A picture from the slug's own words, or None."""
    p = [t for t in sl.replace('-', '_').split('_') if t]
    if not p:
        return None
    for fam in FAMS:
        r = fam(sl, p)
        if r:
            return r
    # sentences / sums: sentence_14_minus_5_eq_9, card_7_plus_5, sum_12_plus_box_20
    if p[0] in ('sentence', 'card', 'sum', 'fact', 'equals', 'is', 'makes', 'worth', 'double') or 'plus' in p or 'minus' in p:
        rest = p[1:] if p[0] in ('sentence', 'card', 'sum') else p
        if p[0] in ('equals', 'is'):
            rest = ['eq'] + p[1:]
        c = calc(rest) if p[0] not in ('makes', 'worth', 'double') else None
        if p[0] == 'makes' and len(p) == 2 and num(p[1]) is not None:
            c = f'? + ? = {num(p[1])}'
        if p[0] == 'worth' and len(p) == 2 and num(p[1]) is not None:
            c = f'= {num(p[1])}'
        if p[0] == 'double' and len(p) == 2 and num(p[1]) is not None:
            c = f'{num(p[1])} + {num(p[1])}'
        if c:
            return card_of(c.replace('= ?', '= ?'))
    if p[0] in ('greater', 'more', 'bigger') and p[1:2] == ['than'] and len(p) == 3 and num(p[2]) is not None:
        return card_of(f'> {num(p[2])}', '#EEFBEA')
    if p[0] in ('less', 'smaller', 'fewer') and p[1:2] == ['than'] and len(p) == 3 and num(p[2]) is not None:
        return card_of(f'< {num(p[2])}', '#FFF0F5')
    if p[0] in ('pair', 'compare', 'cards', 'pattern', 'strip', 'number') and all(num(t) is not None for t in p[1 + (p[0] == 'number' and p[1:2] == ['cards']):]):
        vals = [num(t) for t in p[1:] if num(t) is not None]
        if p[0] == 'pattern' or p[0] == 'strip':
            return track(vals + ['?'])
        if vals:
            return cards(vals)
    if p[0] == 'price' and len(p) == 2 and p[1][1:].isdigit():
        return S(100, 160, 70) + price_tag('R' + p[1][1:])
    if p[0] in ('house', 'gate', 'bus', 'taxi', 'name', 'door') and len(p) == 2 and p[1].isdigit():
        base = {'house': 'house', 'gate': 'gate', 'bus': 'bus', 'taxi': 'taxi', 'door': 'door', 'name': None}[p[0]]
        o = S(100, 186, 90)
        if base and drawn(base):
            o += thing(drawn(base), 100, 96, .7)
        return o + R(56, 140, 88, 40, WHITE, rx=6, sw=4) + text(p[1], 100, 168, fit(p[1], 76, 24))
    if p[0] == 'clock' and len(p) == 3 and p[1].isdigit() and p[2].isdigit():
        return clock_pic(int(p[1]), int(p[2]))
    if p[0] == 'clocks' and len(p) >= 3:
        return None
    if p[0] == 'tally':
        n = num(p[-1])
        if n is not None:
            o = S(100, 160, 90)
            for i in range(-(-n // 5)):
                o += tally(min(5, n - 5 * i), 30 + i * 50, 80)
            return o
    if p[0] == 'ten' and p[1:2] == ['frame'] and len(p) == 3:
        n = 0 if p[2] == 'empty' else num(p[2])
        if n is not None:
            return S(100, 150, 90) + ten_frame(n, 25, 70)
    if p[0] == 'dice' and len(p) == 2 and num(p[1]):
        return S(100, 170, 70) + dicef(num(p[1]), 100, 100, 110)
    if p[:2] == ['base', 'ten'] and len(p) == 8:
        return base_ten(int(p[2]), int(p[4]), int(p[6]))
    if p[0] == 'place' and p[1:2] == ['value'] and len(p) == 3 and p[2].isdigit():
        v = int(p[2])
        return base_ten(0, v // 10, v % 10)
    if p[0] == 'flards' and all(t.isdigit() for t in p[1:]):
        return cards(p[1:])
    if p[0] in ('fact', 'bond') and all(t.isdigit() for t in p[-3:]):
        a, b, c = p[-3:]
        return S(100, 186, 90) + C(100, 50, 30, Y, 4) + C(50, 146, 30, B, 4) + C(150, 146, 30, G, 4) + P('M84 74 L62 120 M116 74 L138 120', None, 4) + texts([(c, 100, 60), (a, 50, 156), (b, 150, 156)], 22)
    if p[0] == 'notes' and all(t.lstrip('r').isdigit() or t == 'coin' for t in p[1:]):
        vals = [int(t.lstrip('r')) for t in p[1:] if t.lstrip('r').isdigit()]
        o = S(100, 186, 90)
        rows_ = -(-min(len(vals), 6) // 2)
        for i, v in enumerate(vals[:6]):
            cx, cy = (100 if len(vals) == 1 else 56 + (i % 2) * 88), 100 + (i // 2 - (rows_ - 1) / 2) * 56
            o += note(v, cx, cy, 82) if v >= 10 else coin(f'r{v}', cx, cy, 24)
        return o
    if p[0] == 'calendar' or p[0] in ('month', 'date'):
        mon = next((t.capitalize() for t in p if t in MONTHS), '?')
        return calendar(mon, h(sl) % 7, 30,
                        {int(t): Y for t in p if t.isdigit() and 0 < int(t) <= 30})
    # fractions on a shape
    f = fr_of(p)
    if f and (p[0] in ('bar', 'rect', 'circle', 'square', 'strip', 'fraction', 'flag', 'hexagon', 'triangle', 'shaded') or len(p) <= 3):
        shape = p[0] if p[0] in ('circle', 'square', 'strip', 'flag', 'hexagon', 'triangle') else 'bar'
        n, k = f
        return frac(shape, n, min(k, n), 'unequal' in p)
    if p[0] in ('rect', 'circle', 'square', 'bar') and ('equal' in p or 'unequal' in p):
        n = next((num(t) for t in p if num(t)), 2)
        return frac({'circle': 'circle', 'square': 'square'}.get(p[0], 'bar'), n, 0, 'unequal' in p or n == 2 and 'parts' in p and 'equal' not in p)
    # tutor: the tutor and what she got wrong (from her pack when known)
    if p[0] == 'tutor' and sl in content.TUTOR_CTX:
        return None
    if p[0] == 'tutor':
        rest = [t for t in p[1:] if t not in ('wrong', 'counts', 'reads', 'says', 'writes', 'adds', 'finds', 'names', 'orders', 'points', 'count', 'puts')]
        inner = compose('_'.join(rest)) if rest else None
        if inner is None:
            nums = [t for t in p if t.isdigit()]
            for t in rest:
                d = drawn(t)
                if d:
                    inner = S(100, 180, 70) + thing(d, 100, 100, .7)
                    break
            if inner is None and nums:
                inner = card_of(' '.join(nums))
        return tutor_with(inner) if inner else None
    if p[0] in ('shape', 'triangle', 'circle', 'square', 'rectangle', 'oval', 'star') and all(t in COL or t in SIZE or t in ('shape', 'triangle', 'circle', 'square', 'rectangle', 'oval', 'star', 'point', 'thin') for t in p):
        kind = next(t for t in p if t in ('triangle', 'circle', 'square', 'rectangle', 'oval', 'star'))
        col = next((COL[t] for t in p if t in COL), None)
        sz = 70 + 90 * SIZE.get(next((t for t in p if t in SIZE), 'big'), .62)
        return S(100, 182, 70) + shp(kind, 100, 100, sz, col=col)
    # composer: things, counts, colours, sizes, positions
    things, n, col, size, prep, cross = [], None, None, None, None, 0
    i = 0
    while i < len(p):
        t = p[i]
        hit_ = None
        for j in range(len(p), i + 1, -1):
            c_ = drawn('_'.join(p[i:j]))
            if c_ and not text_card(c_):
                hit_ = (c_, j)
                break
        if hit_:
            things.append(hit_[0])
            i = hit_[1]
            continue
        if t in PREP and things:
            prep = PREP[t]
        elif t in COL:
            col = COL[t]
        elif t in SIZE:
            size = t
        elif num(t) is not None:
            if 'circled' == p[i - 1] if i else False:
                cross = num(t)
            elif n is None:
                n = num(t)
        elif t in ('of', 'to', 'the', 'a', 'and', 'with', 'about', 'circled', 'in', 'icon', 'object', 'toy', 'shape', 'pile', 'group', 'groups', 'row', 'plus', 'take', 'away', 'crossed', 'side'):
            pass
        elif t in STOP:
            pass
        else:
            d = drawn(t)
            if d is None or len(t) < 3 or text_card(d):
                return None
            things.append(d)
        i += 1
    if not things:
        return None
    if prep == 'on' and len(things) >= 2 and not text_card(things[0]):
        return S(100, 186, 86) + thing(things[1], 100, 136, .62) + thing(things[0], 100, 136 - 52, .36)
    if prep == 'behind' and len(things) >= 2:
        return S(100, 186, 86) + thing(things[0], 136, 96, .46) + thing(things[1], 84, 120, .6)
    if prep and len(things) >= 2:
        return rel(things[0], things[1], prep if prep in ('on', 'under', 'in', 'behind', 'in_front', 'next', 'left', 'right', 'above', 'over', 'below') else 'next')
    if len(things) == 1:
        a = things[0]
        if n and n > 1:
            return many(a, min(n, 30), col, ring=cross)
        s = SIZE.get(size, .7)
        return S(100, 186, 40 + 70 * s) + obj(a, 100, 186 - 100 * s, s, col)
    # several things only when the slug joins them ("lemon_and_strawberry"),
    # never "owls_five_beaks" (a part of the thing, not a second thing)
    if PARTS & set(p):
        return None
    if len(things) == 2 and things[0] in HOLDERS and (n or 'full' in p):
        # a holder with things in or on it: "plate_apples_3", "box_crayons_11"
        hb, it = things
        k = n or 6
        o = S(100, 186, 90) + thing(hb, 100, 112, .8)
        cols_ = min(k, 5)
        for i in range(min(k, 20)):
            rw, c_ = divmod(i, cols_)
            o += thing(it, 100 + (c_ - (cols_ - 1) / 2) * 26, 96 + (rw - (-(-k // cols_) - 1) / 2) * 26, .12)
        return o
    if p[0] in ('row', 'pattern') and len(things) >= 2:
        seq = (things * 3)[:6] if len(things) == 2 and p[0] == 'pattern' else things
        return row_seq(seq)
    if len(things) == 2:
        return pair(things[0], things[1])
    if len(things) == 3:
        return trio(*things)
    return quad(*things[:4])


MONTHS = 'january february march april may june july august september october november december'.split()
NAMES = {'thabo': 'jabu', 'kagiso': 'neo', 'mandla': 'sipho', 'pieter': 'boy', 'sipho': 'sipho', 'ayanda': 'thandi',
         'anika': 'lebo', 'lerato': 'zola', 'naledi': 'thandi', 'zanele': 'girl', 'gogo': 'gogo'}
SHAPEW = {'circle': 'c', 'circles': 'c', 'square': 's', 'squares': 's', 'triangle': 't', 'triangles': 't', 'star': 'star',
          'stars': 'star', 'moon': 'moon', 'heart': 'star', 'box': 's', 'ball': 'c', 'blocks': 's', 'shapes': 'c'}


def kid(name, x=100, y=182, s=.8, **kw):
    return who_(NAMES.get(name, ['boy', 'girl', 'sipho', 'zola', 'neo', 'thandi', 'lebo', 'jabu'][h(name) % 8]), x, y, s, **kw)


def people(sl, p):
    if p[0] in ('child', 'portrait', 'school') and len(p) == 2 and p[1] in NAMES:
        if p[0] == 'portrait':
            return R(30, 14, 140, 172, '#FFF6D8', rx=10, sw=6) + kid(p[1], 100, 236, 1.2)
        if p[0] == 'school':
            return S(100, 186, 90) + thing(drawn('school') or 'house', 140, 100, .6) + kid(p[1], 52, 184, .62)
        return S(100, 186, 60) + kid(p[1], 100, 184, .9)
    if p[0] == 'family' and len(p) == 2:
        return S(100, 186, 92) + who_('man', 40, 184, .62) + who_('woman', 90, 184, .6) + kid(p[1], 136, 184, .46) + kid(p[1][::-1], 172, 184, .4)
    if len(p) >= 3 and p[0] in NAMES and drawn(p[-1]):
        how = PREP.get(p[1])
        if how:
            if how == 'in':
                return S(100, 186, 76) + thing(drawn(p[-1]), 100, 110, .8) + kid(p[0], 100, 110, .35)
            return S(100, 186, 76) + thing(drawn(p[-1]), 110, 108, .78) + kid(p[0], {'behind': 128, 'next': 40, 'in_front': 90}.get(how, 40), 184 if how != 'behind' else 150, .5 if how != 'behind' else .4)
    if p[0] in NAMES and p[1:2] == ['balloons'] and p[-1].isdigit():
        n = int(p[-1])
        return S(100, 186, 70) + kid(p[0], 100, 184, .6) + ''.join(thing('balloon', 30 + 140 * i / max(1, n - 1), 40, .2) for i in range(n))
    return None


def number_things(sl, p):
    if p[:2] == ['number', 'line'] or p[:1] == ['line'] and p[1:2] == ['ten']:
        if p[0] == 'line':
            j = num(p[-1])
            return nline(list(range(0, 11)), jumps=[(a, a + j) for a in range(0, 10, j)]) if j else None
        r = nl_pic(sl)
        if r:
            return r
        nums = [num(t) for t in p if num(t) is not None]
        if 'tens' in p and nums:
            return nline(list(range(0, nums[-1] + 1, max(10, nums[-1] // 10))))
        if 'hundreds' in p and nums:
            return nline(list(range(0, nums[-1] + 1, 100)))
        if 'fifties' in p and len(nums) >= 2:
            return nline(list(range(nums[0], nums[1] + 1, 50)))
        if 'jumps' in p and len(nums) >= 2:
            return nline(list(range(nums[0], nums[1] + 1)), jumps=[(i, i + 1) for i in range(nums[1] - nums[0])])
        if 'jump' in p and len(nums) >= 2:
            return nline(list(range(0, 11)), jumps=[(nums[0], nums[0] + nums[1])])
        if 'to' in p and len(nums) >= 2:
            lo, hi = nums[0], nums[1]
            st = 1 if hi - lo <= 10 else (5 if hi - lo <= 25 else 10)
            return nline(list(range(lo, hi + 1, st)))
        return nline(list(range(0, 11)))
    if p[:2] == ['number', 'chart'] or p[:2] == ['hundred', 'chart']:
        nums = [num(t) for t in p if num(t) is not None] or [1]
        st = nums[0] if nums[0] > 1 else 1
        o = S(100, 186, 90) + R(10, 10, 180, 170, WHITE, rx=6)
        items = []
        for i in range(50):
            r_, c_ = divmod(i, 10)
            v = st + i * (2 if len(nums) > 1 and nums[-1] - st > 100 else 1) if 'tens' not in p else (i + 1) * 10
            items.append((str(v), 19 + c_ * 18, 34 + r_ * 32))
        return o + texts(items, 8)
    if p[:2] == ['number', 'track']:
        nums = [num(t) for t in p if num(t) is not None]
        return track(list(range(nums[0], nums[1] + 1))) if len(nums) >= 2 else None
    if p[:2] in (['number', 'cards'], ['numerals', 'eleven']) or p[0] == 'numerals':
        nums = [num(t) for t in p if num(t) is not None]
        if len(nums) == 2 and nums[1] - nums[0] < 8:
            nums = list(range(nums[0], nums[1] + 1))
        return cards(nums or [1, 2, 3])
    if p[:2] == ['number', 'pattern']:
        return track([2, 4, 6, 8, '?'])
    if p[0] == 'ten' and p[1] == 'frames':
        nums = [num(t) for t in p[2:] if num(t) is not None]
        full = nums[0] if nums else 2
        extra = nums[1] if len(nums) > 1 else 0
        k = full + (1 if extra else 0)
        o = S(100, 186, 90)
        for i in range(k):
            o += g(10 + (i % 2) * 92, 10 + (i // 2) * 40, .5, ten_frame(10 if i < full else extra, 25, 70))
        return o
    if p[:2] == ['two', 'ten'] or p[:2] == ['ten', 'hundreds']:
        return S(100, 186, 90) + g(0, -30, 1, ten_frame(10, 25, 70)) + g(0, 40, 1, ten_frame(10, 25, 70))
    if p[0] in ('beads', 'bead', 'counters', 'counter', 'dots', 'bugs', 'drawing', 'buttons', 'marbles', 'sweets', 'shells', 'leaves', 'oranges', 'stickers', 'raindrops', 'balls'):
        return counted(sl, p)
    if p[0] == 'groups' and len(p) == 4 and p[2] == 'of':
        a, b = num(p[1]), num(p[3])
        return S(100, 186, 90) + ''.join(R(8 + i * 184 / a + 3, 40, 184 / a - 6, 120, WHITE, rx=12, sw=4) + counters([RED] * b, y=100, r=min(10, 184 / a / b / 2.4), x1=8 + i * 184 / a + 8, x2=8 + (i + 1) * 184 / a - 8, rows=1 if b <= 3 else 2) for i in range(a))
    if p[0] == 'groups' and p[1] == 'unequal':
        return many('apple', 0, groups=[num(t) for t in p[2:]])
    if p[0] == 'tower' or p[0] == 'box' and p[1] == 'tower':
        n = num(p[-1]) or 5
        return S(100, 186, 60) + cube_stack(n, 86, 180, s=min(20, 160 / n))
    if p[0] in ('time',) and len(p) >= 2:
        n = num(p[1])
        if n is not None:
            return card_of(f'{n} h')
    if p[0] == 'clocks' or p[0] == 'clock' and 'to' in p:
        nums = [int(t) for t in p if t.isdigit()]
        if len(nums) >= 2:
            a, b = nums[0], nums[1] if nums[1] > 3 else nums[1]
            return S(100, 186, 90) + g(-2, 14, .5, clock_pic(a % 12 or 12, 0)) + arrow(90, 104, 110, 104) + g(98, 14, .5, clock_pic(b % 12 or 12, 30 if 'half' in p or (len(nums) > 2 and nums[2] == 30) else 0))
    return None


def counted(sl, p):
    kind = p[0].rstrip('s') if p[0] not in ('dots', 'drawing', 'counter', 'counters') else 'counter'
    nums = [num(t) for t in p[1:] if num(t) is not None]
    cols = [COL[t] for t in p if t in COL]
    if kind == 'bead' and len(p) == 2 and p[1] in COL:
        return S(100, 170, 60) + C(100, 100, 50, COL[p[1]], 6) + C(100, 100, 12, WHITE, 4)
    if p[:2] == ['bead', 'string'] or kind == 'bead' and 'ten' in p:
        nums = nums or [10]
        cs = []
        for i, n in enumerate(nums):
            cs += [[RED, BLUE][i % 2]] * n
        return S(100, 150, 90) + beads(cs)
    if 'tens' in p and kind in ('bead', 'counter'):
        t = nums[0] if nums else 1
        o_ = nums[1] if len(nums) > 1 else 0
        if 'hundred' in p:
            t, o_ = 10 + (nums[0] if nums else 0), nums[1] if len(nums) > 1 else 0
        return S(100, 186, 90) + ''.join(beads([RED] * 5 + [BLUE] * 5, y=20 + i * (150 / max(t, 1)), r=min(7, 75 / max(t, 1))) for i in range(min(t, 20))) + (beads([GOLD] * o_, y=176, x1=14, x2=14 + 17 * o_) if o_ else '')
    if 'circled' in p and len(nums) >= 2:
        return many(kind_drawn(kind), nums[0], ring=nums[1])
    if ('in' in p or 'two' in p and 'groups' in p) and len(nums) >= 2 and nums[1] and nums[0] % nums[1] == 0 and nums[1] <= 5:
        return many(kind_drawn(kind), 0, groups=[nums[0] // nums[1]] * nums[1])
    if 'in' in p and len(nums) >= 2 and 'fives' in p or 'tens' in p and 'in' in p:
        n = nums[0]
        per = 5 if 'fives' in p else 10
        return many(kind_drawn(kind), 0, groups=[per] * min(n // per, 8)) if n // per <= 4 else S(100, 186, 90) + ''.join(beads([RED] * per, y=24 + i * 160 / (n // per), r=min(8, 70 / (n // per)), x1=40, x2=160) for i in range(n // per))
    if 'take' in p or 'crossed' in p:
        return many(kind_drawn(kind), nums[0], cross=nums[-1] if len(nums) > 1 else 1)
    if 'groups' in p and nums:
        return many(kind_drawn(kind), 0, groups=nums[:4])
    if 'and' in p or 'plus' in p or 'split' in p or len(nums) == 2:
        if len(nums) >= 2:
            return many(kind_drawn(kind), 0, groups=nums[:3])
        if 'split' in p and nums:
            return many(kind_drawn(kind), 0, groups=[nums[0] // 2, nums[0] - nums[0] // 2])
    if 'rows' in p and nums:
        return many(kind_drawn(kind), nums[0] * (nums[1] if len(nums) > 1 else 1))
    if cols and kind in ('bead', 'counter'):
        reps = nums or [1] * len(cols)
        cs = []
        if len(nums) == len(cols):
            for c, n in zip(cols, nums):
                cs += [c] * n
        else:
            cs = (cols * 4)[:max(6, len(cols) * 3)] if 'pattern' in p or len(cols) > 1 else cols * 6
        return S(100, 150, 90) + beads(cs)
    if nums:
        return many(kind_drawn(kind), nums[0])
    return None


def kind_drawn(kind):
    if kind in ('counter', 'dot', 'bead'):
        return '@counter'
    for k in (kind, {'bug': 'ladybird'}.get(kind, kind)):
        if drawn(k):
            return drawn(k)
    raise KeyError(kind)


PV = {'ones': 0, 'one': 0, 'tens': 1, 'ten': 1, 'hundreds': 2, 'hundred': 2}


def place_value(sl, p):
    """'card_7_ones', 'seven_hundreds', 'nine_in_tens', 'rods_4_tens_7_ones', 'bundles_2_hundreds_3_tens'."""
    q = [t for t in p if t not in ('card', 'in', 'rods', 'bundles', 'bundle', 'play', 'money', 'piles', 'tens_rods', 'of', 'beads', 'counters', 'sticks')]
    if not q or not any(t in ('ones', 'tens', 'hundreds') for t in q):
        return None
    v = [0, 0, 0]
    i, seen = 0, False
    while i < len(q):
        n = num(q[i])
        if n is not None and i + 1 < len(q) and q[i + 1] in PV:
            v[PV[q[i + 1]]] += n
            i += 2
            seen = True
            continue
        if n is None and q[i] not in PV:
            return None
        i += 1
    if not seen or v[2] > 12 or v[1] > 20 or v[0] > 20:
        return None
    if p[0] == 'sticks':
        return S(100, 186, 90) + sticks_pic(v[1], v[0])
    return base_ten(v[2], v[1], v[0])


def counts_in(sl, p):
    """'counters_70_in_tens', 'counters_30_in_fives', 'marbles_six_fives', 'sweets_eight_fives'."""
    nums = [num(t) for t in p if num(t) is not None]
    per = 5 if 'fives' in p else 10 if 'tens' in p else 2 if 'twos' in p or 'pairs' in p else None
    if not per or not nums or p[0] not in ('counters', 'marbles', 'sweets', 'beans', 'bottle', 'dots', 'beads'):
        return None
    total = nums[0] if 'in' in p else nums[0] * per
    rows_ = total // per
    if rows_ < 1 or rows_ > 12:
        return None
    r = min(8, 74 / rows_, 170 / per / 2.6)
    col = {'marbles': BLUE, 'sweets': ROSE, 'beans': BROWN}.get(p[0], RED)
    return S(100, 186, 90) + ''.join(R(round(100 - per * r * 1.3 - 6, 1), round(100 + (j - (rows_ - 1) / 2) * r * 2.6 - r - 3, 1), round(per * r * 2.6 + 12 - r * .6, 1), round(2 * r + 6, 1), WHITE, rx=r + 3, sw=3) +
                                    ''.join(C(round(100 + (k - (per - 1) / 2) * r * 2.6, 1), round(100 + (j - (rows_ - 1) / 2) * r * 2.6, 1), round(r, 1), col, 3) for k in range(per)) for j in range(rows_))


FAMS = [people, place_value, counts_in, number_things]


def fill_jar(slug, n, col):
    o = S(100, 182, 56) + thing('glass_jar', 100, 104, .9)
    r = 9 if n <= 15 else 6 if n <= 40 else 4
    per = int(84 / (2.2 * r))
    for i in range(min(n, per * int(100 / (2.1 * r)))):
        rw, c_ = divmod(i, per)
        o += C(round(62 + r + c_ * 2.2 * r + (rw % 2) * r * .6, 1), round(166 - r - rw * 2 * r, 1), r, col, 2.5)
    return o


SCENE = {'pizza': ('pizza', 'circle'), 'cake': ('cake', 'circle'), 'chocolate': ('chocolate', 'bar')}


def more_things(sl, p):
    nums = [num(t) for t in p if num(t) is not None]
    if p[0] == 'tray' and p[1:2] == ['eggs'] and nums:
        n = nums[0]
        cols_ = 5 if n % 5 == 0 or n < 10 else 4 if n % 4 == 0 else 6
        rows_ = -(-n // cols_)
        o = S(100, 186, 90) + R(16, 100 - rows_ * 17 - 8, 168, rows_ * 34 + 16, TAN, rx=10)
        return o + ''.join(E(round(100 + (i % cols_ - (cols_ - 1) / 2) * 30, 1), round(100 + (i // cols_ - (rows_ - 1) / 2) * 34, 1), 11, 14, CREAM, 3) for i in range(n))
    if p[0] == 'jar':
        col = {'sweets': ROSE, 'marbles': BLUE, 'beans': BROWN}.get(p[1] if len(p) > 1 else '', RED)
        if p[1:] == ['small']:
            return S(100, 182, 40) + thing('glass_jar', 100, 130, .5)
        return fill_jar(sl, nums[0] if nums else 12, col) if nums else None
    if p[0] in ('pizza',) or p[0] in ('cake', 'chocolate') and nums:
        n = nums[0] if nums else 4
        if p[0] == 'chocolate':
            return frac('bar', n, 0)
        return S(100, 182, 80) + frac_circle(n, 0, col='#F2A65A', light='#FFE08A' if p[0] == 'pizza' else PK)
    if p[0] == 'pictograph' or p[0] in ('chart', 'graph', 'tally') and len(p) >= 2:
        icons = [drawn(t) for t in p[1:] if drawn(t) and num(t) is None]
        if not icons and p[0] == 'tally' and nums:
            return S(100, 160, 90) + ''.join(tally(min(5, nums[0] - 5 * i), 30 + i * 50, 80) for i in range(-(-nums[0] // 5)))
        if not icons:
            icons = [drawn(x) for x in ('ball', 'apple', 'car') if drawn(x)][:max(2, len(nums) or 3)]
        vals = nums if len(nums) == len(icons) else [3 + (h(sl + i_) % 4) for i_ in icons]
        if p[0] == 'tally':
            return S(100, 186, 90) + ''.join(thing(ic, 34, 40 + i * 50, .2) + tally(v, 70, 22 + i * 50, 36) for i, (v, ic) in enumerate(zip(vals, icons[:3])))
        if p[0] == 'chart' and len(icons) == 1 and nums:
            return S(100, 186, 90) + chart_bars([nums[0]], icons)
        return pictograph(vals[:4], icons[:4], RED) if p[0] == 'pictograph' else S(100, 186, 90) + chart_bars(vals[:4], icons[:4])
    if p[0] == 'socks' or p[0] == 'gloves' or p[0] == 'shoes' and 'pairs' in p:
        base = {'socks': 'sock', 'gloves': 'glove', 'shoes': 'shoe'}[p[0]]
        if 'odd' in p:
            return S(100, 186, 80) + obj(base, 62, 100, .5) + obj(base, 138, 100, .5, RED)
        k = 1 if 'one' in p or p[1:] in (['pair'], ['matching', 'pair']) else 2 if 'two' in p else (nums[0] // 2 if nums and 'in' in p else nums[0] if nums else 1)
        return many(base, 0, groups=[2] * min(k, 8)) if k > 1 else S(100, 186, 80) + obj(base, 66, 100, .5) + obj(base, 134, 100, .5)
    if p[0] in ('steps',) and len(p) == 3:
        n = num(p[2])
        back = p[1] == 'back'
        o = S(100, 186, 90) + kid('sipho', 100 if back else 40, 184, .5, flip=back)
        for i in range(n):
            x = (100 - 30 * (i + 1)) if back else 40 + 30 * (i + 1)
            o += E(x, 172, 10, 6, BROWN, 3)
        return o + arrow(100 if back else 50, 40, 40 if back else 140, 40)
    if p[0] == 'arrow' and len(p) == 2:
        d = {'back': (150, 100, 50, 100), 'forward': (50, 100, 150, 100), 'down': (100, 40, 100, 160), 'up': (100, 160, 100, 40)}[p[1]]
        return S(100, 182, 60) + arrow(*d, sw=14)
    if p[0] in ('hand', 'hands', 'fingers', 'count') and ('counters' in p or 'fingers' in p):
        n = nums[0] if nums else (10 if 'ten' in p else 5)
        o = S(100, 186, 90) + obj('hand', 100 if n <= 5 else 60, 110, .7)
        if n > 5:
            o += obj('hand', 140, 110, .7)
        if 'counters' in p:
            o += ''.join(C(40 + i * 24, 40, 9, RED, 3) for i in range(n))
        return o
    if p[0] in ('sport', 'transport', 'icon') and len(p) == 2:
        d = drawn({'soccer': 'ball', 'rugby': 'rugby_ball', 'walk': 'walk'}.get(p[1], p[1])) or drawn(p[1])
        return S(100, 176, 70) + thing(d, 100, 104, .7) if d else None
    if p[0] == 'unit':
        ks = [t for t in p[1:]]
        return S(100, 150, 90) + R(20, 62, 160, 76, WHITE, rx=12, sw=4, extra='stroke-dasharray="10 8"') + pat([(k_, GOLD if k_ == 'star' else '#F2C94C' if k_ == 'moon' else ORANGE) for k_ in [{'sun': 'c', 'moon': 'moon', 'star': 'star'}[k] for k in ks]], y=100)
    if p[0] in ('pattern', 'row', 'drawing', 'drawn') and any(t in ('ab', 'abab', 'aab', 'abc', 'repeat', 'repeating', 'random', 'broken', 'correct', 'growing', 'red', 'big', 'star', 'wavy', 'zigzag', 'dotted', 'core', 'copy') for t in p):
        cs = [COL[t] for t in p if t in COL] or [RED, BLUE, GOLD]
        ks = [SHAPEW[t] for t in p if t in SHAPEW] or ['c', 's', 't']
        if 'wavy' in p or 'zigzag' in p or 'dotted' in p or 'lines' in p:
            d = 'M14 100 ' + ''.join(f'Q{24 + 40 * i} {70 if "wavy" in p else 100} {34 + 40 * i} 100 T{54 + 40 * i} 100 ' for i in range(4)) if 'wavy' in p else 'M14 120 ' + ''.join(f'L{34 + 40 * i} 80 L{54 + 40 * i} 120 ' for i in range(4))
            return S(100, 150, 90) + P(d, None, 8, 'stroke-dasharray="4 14"' if 'dotted' in p else '')
        if 'growing' in p:
            return S(100, 176, 90) + ''.join(C(30 + i * 46 + j % 2 * 0, 160 - j * 22, 9, RED, 3) for i in range(4) for j in range(i + 1))
        if 'random' in p or 'broken' in p:
            seq = [(ks[(h(sl) >> i) % len(ks)], cs[(h(sl) >> (i + 3)) % len(cs)]) for i in range(6)]
            if 'broken' in p:
                seq = [(ks[i % 2], cs[i % 2]) for i in range(6)]
                seq[4] = seq[3]
            return pat(seq)
        unit = 3 if 'abc' in p or len(ks) >= 3 and 'ab' not in p else 2
        if 'aab' in p:
            seq = [(ks[0], cs[0]), (ks[0], cs[0]), (ks[1 % len(ks)], cs[1 % len(cs)])] * 2
        elif 'big' in p:
            seq = [('c', cs[0], 16), ('c', cs[0], 8)] * 3
        else:
            seq = [(ks[i % unit % len(ks)], cs[i % unit % len(cs)]) for i in range(6)]
        return pat(seq)
    if p[0] in ('triangle',) and p[1:2] == ['point']:
        up = p[2] == 'up'
        return S(100, 182, 70) + P('M100 30 L170 160 H30 Z' if up else 'M30 40 H170 L100 170 Z', GREEN)
    if p[0] in ('raindrops', 'leaves', 'shells', 'sweets', 'oranges', 'beans') and nums and len(p) == 2:
        d = {'raindrops': 'raindrop', 'leaves': 'leaf', 'shells': 'shell', 'sweets': 'sweet', 'oranges': 'orange', 'beans': 'bean'}[p[0]]
        if d == 'raindrop':
            return S(100, 186, 90) + ''.join(P(f'M{x} {y - 16} Q{x + 12} {y + 2} {x} {y + 8} Q{x - 12} {y + 2} {x} {y - 16} Z', SKY, 3) for x, y in
                                            [(30 + (i % 5) * 35, 60 + (i // 5) * 50) for i in range(nums[0])])
        return many(drawn(d), nums[0])
    if p[0] in ('plates',) and nums and len(nums) >= 2 and nums[0] <= 6 and nums[1] <= 6:
        return S(100, 186, 90) + ''.join(E(54 + 92 * i, 120, 40, 14, WHITE) + ''.join(thing('cookie', 54 + 92 * i + (j - (nums[i] - 1) / 2) * 16, 108 - (j % 2) * 8, .14) for j in range(nums[i])) for i in range(2))
    if p[0] in ('month', 'date') or p[0] == 'calendar':
        mon = next((t.capitalize() for t in p if t in MONTHS), '?')
        return calendar(mon, h(sl) % 7, 28, {int(t): Y for t in p if t.isdigit() and 0 < int(t) <= 28})
    if p[0] == 'bottle' and p[1:2] and (p[1] in ('1', '2', '500')):
        return S(100, 186, 60) + thing('bottle', 100, 110, .8) + R(64, 112, 72, 30, WHITE, rx=6, sw=4) + text(p[1] + (' ml' if p[1] == '500' else ' l'), 100, 134, 16)
    return None


FAMS.insert(0, more_things)



def row_seq(slugs):
    n = len(slugs)
    gap = 184 / n
    return S(100, 150, 90) + ''.join(thing(sl, 8 + gap * (i + .5), 100, min(.36, gap / 200 * 1.1)) for i, sl in enumerate(slugs))


def dicef(n, cx, cy, w):
    o = R(cx - w / 2, cy - w / 2, w, w, WHITE, rx=w * .18, sw=5)
    pos = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
           5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}[n]
    return o + ''.join(dot(cx + a * w * .27, cy + b * w * .27, w * .08) for a, b in pos)


def resolves(sl):
    """True when the app already shows a drawing for sl (alias, plural,
    counted 'owls_nine' or a tutor slug that the tutor table covers)."""
    s = sl.strip().lower()
    if drawn(s):
        return True
    q = s.split('_')
    if len(q) >= 2 and q[-1] in U and '_'.join(q[:-1]) not in ('family', 'families', 'people', 'children', 'kids', 'friends') and drawn('_'.join(q[:-1])):
        return True
    if q[0] == 'tutor':
        import t09
        if s in t09.T:
            return True
        return any(resolves('_'.join(q[i:])) for i in range(1, len(q)))
    return False


for sl in TODO:
    if sl in lib.ALL or resolves(sl):
        continue
    # phrases: "half an hour", "five, six, eight", "Thabo" - printed as a card
    if ' ' in sl or ',' in sl or sl[:1].isupper() or "'" in sl:
        art(sl, card_of(sl.replace(',', ', ').replace('  ', ' ')))
        continue
    try:
        pic = compose(sl)
    except (KeyError, IndexError, ValueError, ZeroDivisionError, StopIteration, TypeError):
        pic = None
    if not pic and not sl.startswith('tutor') and sl.replace('_', '').isalpha() and (len(sl.split('_')) == 1 or set(sl.split('_')) & WORDY):
        # a word the packs use as an answer ("taller", "equal", "repeats")
        pic = card_of(sl.replace('_', ' '))
    if pic:
        art(sl, pic)
        lib.READ.add(sl)


# The tutor holds a picture from her own pack: the show picture first.
import t09
for sl in TODO:
    if sl.startswith('tutor') and sl not in lib.ALL and not resolves(sl) and sl in content.TUTOR_CTX:
        for c in content.TUTOR_CTX[sl]:
            d = c if c in lib.ALL else drawn(c)
            if d and not d.startswith('tutor'):
                t09.T[sl] = d
                break
