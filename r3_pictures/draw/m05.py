# The Grades R-3 language packs (English Home Language, lessons #296-#311,
# and the First Additional Language and Life Skills packs that follow):
# sentence strips, word, letter and name cards, books, pages, covers,
# signs, posters, speech bubbles, captions, comic strips, and children
# doing things.
#
# Like m01, the picture is read from the slug: "sentence_the_moon_is_round"
# is a sentence strip that says "The moon is round.", "book_cover_dictionary"
# is a book with that title, "naledi_reading_book" is Naledi holding a book.
# Families are broad on purpose (any "caption_", any "<name>_<doing>"), so
# the next language batches mostly draw themselves. Runs last, so every
# hand drawing and m01 reading wins over these.
from sk import *
from mkit import *
from t04 import sent
from kit import h, bubble_say, thing
from font import boxed, fit, width, text
from lib import body
from m01 import card_of, kid, drawn, resolves, NAMES, COL, text_card
from kit import wrap
import content
import lib

TODO = [s for s in sorted(content.SLUGS) if s not in lib.ALL and s not in lib.ALIAS]

# children's names the packs use (South African), each drawn as one of the kids
KIDNAMES = set(NAMES) | {'aisha', 'lwazi', 'mpho', 'johan', 'zodwa', 'zola', 'sizwe', 'thandi', 'lebo', 'neo', 'jabu',
                         'palesa', 'karabo', 'bongani', 'themba', 'nomsa', 'lindiwe', 'tumi', 'kabelo', 'busi', 'refilwe',
                         'amahle', 'liam', 'emma', 'fatima', 'yusuf', 'nandi', 'sello', 'tshepo', 'dineo', 'katlego',
                         'musa', 'zinhle', 'hlengiwe', 'ruan', 'anele', 'siya', 'lungi', 'khanyi', 'vusi', 'onke'}
GROWN = {'mum': 'mama', 'mom': 'mama', 'mama': 'mama', 'gogo': 'gogo', 'granny': 'gogo', 'grandma': 'gogo',
         'mkhulu': 'mkhulu', 'grandpa': 'mkhulu', 'dad': 'man', 'baba': 'man', 'uncle': 'man', 'aunt': 'woman',
         'teacher': 'teacher', 'nurse': 'woman', 'doctor': 'man', 'farmer': 'man', 'man': 'man', 'woman': 'woman',
         'father': 'man', 'mother': 'mama', 'police': 'man', 'driver': 'man', 'shopkeeper': 'woman'}
GROUP = {'children', 'kids', 'class', 'friends', 'partners', 'team', 'learners', 'group', 'both', 'everyone', 'we', 'they', 'pupils'}
ONE = {'child', 'boy', 'girl', 'learner', 'baby', 'i', 'he', 'she', 'me', 'reader', 'speaker', 'listener', 'kid'}
PLACES = {'durban', 'musina', 'soweto', 'limpopo', 'johannesburg', 'pretoria', 'polokwane', 'gqeberha', 'cape', 'town',
          'africa', 'south', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'january',
          'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december',
          'milo', 'english', 'zulu', 'kruger'}
# how a sentence slug says it is written
MODS = {'lower', 'lowercase', 'caps', 'upper', 'capitals', 'spaced', 'squashed', 'messy', 'neat', 'ok', 'correct',
        'wrong', 'stop', 'full', 'no', 'all', 'spaces', 'fixed', 'mixed', 'tidy', 'missing'}
PUNCT = {'question_mark': '?', 'full_stop': '.', 'comma': ',', 'exclamation_mark': '!', 'capital_letter': 'A',
         'speech_marks': '" "', 'apostrophe': "'"}
TEXTY = {'sentence', 'sent', 'copy', 'print', 'strip', 'joined', 'read', 'write', 'writing', 'phrase', 'line', 'text',
         'sight', 'spelling', 'spell', 'say', 'list', 'row', 'column', 'note', 'message', 'diary', 'recipe', 'rhyme',
         'poem', 'answer', 'reason', 'fact', 'opinion', 'clue', 'riddle', 'idea', 'topic', 'news', 'plan', 'step',
         'instruction', 'invite', 'invitation', 'menu', 'speech', 'talk', 'greeting', 'joke', 'word', 'words', 'name'}
STOPW = {'how', 'many', 'much', 'what', 'who', 'is', 'the', 'a', 'and', 'it', 'can', 'see', 'go', 'up', 'in', 'on', 'at'}
PAPER = ['#FFF6D8', '#EAF6FF', '#EEFBEA', '#FFF0F5']
POSE = [('run', dict(legs='run', arms='out')), ('race', dict(legs='run', arms='out')), ('jump', dict(legs='jump', arms='up')),
        ('hop', dict(legs='jump', arms='out')), ('skip', dict(legs='jump', arms='out')), ('danc', dict(legs='jump', arms='up')),
        ('sit', dict(legs='sit')), ('sleep', dict(legs='sit', face='sleep')), ('tired', dict(face='sleep')),
        ('wav', dict(arms='wave')), ('hello', dict(arms='wave')), ('bye', dict(arms='wave')), ('clap', dict(arms='clap')),
        ('cheer', dict(arms='up')), ('stretch', dict(arms='up')), ('reach', dict(arms='reach')), ('point', dict(arms='point')),
        ('kick', dict(legs='kick_r')), ('walk', dict(legs='walk')), ('shout', dict(face='shout', arms='mouth')),
        ('sing', dict(face='open')), ('talk', dict(face='open')), ('tell', dict(face='open')), ('ask', dict(face='open', arms='wave')),
        ('sad', dict(face='sad')), ('cry', dict(face='sad')), ('lost', dict(face='sad')), ('hurt', dict(face='sad')),
        ('angry', dict(face='angry')), ('cross', dict(face='angry')), ('scared', dict(face='open')), ('surprise', dict(face='open')),
        ('listen', dict(arms='ear')), ('hear', dict(arms='ear')), ('think', dict(arms='face')), ('eat', dict(arms='mouth', face='open')),
        ('carry', dict(arms='carry')), ('give', dict(arms='give')), ('share', dict(arms='give')), ('help', dict(arms='give')),
        ('hold', dict(arms='hold')), ('stand', dict()), ('happy', dict()), ('smil', dict())]
HELD = {'read': 'book', 'book': 'book', 'writ': 'pencil', 'draw': 'pencil', 'pencil': 'pencil', 'paint': 'paintbrush',
        'kite': 'kite', 'ball': 'ball', 'soccer': 'ball', 'flower': 'flower', 'phone': 'phone', 'bag': 'bag', 'cake': 'cake',
        'letter': 'envelope', 'card': 'envelope', 'gift': 'gift', 'present': 'gift', 'umbrella': 'umbrella', 'rain': 'umbrella',
        'drink': 'cup', 'water': 'cup', 'bread': 'bread', 'apple': 'apple', 'sandwich': 'sandwich', 'map': 'map'}


def has(name):
    return drawn(name)


def word_text(t):
    if t == 'i':
        return 'I'
    if t in KIDNAMES or t in PLACES or t in GROWN and t in ('gogo', 'mkhulu'):
        return t.capitalize()
    return t


def say(p, end='.'):
    """Words of a sentence slug, written as the slug asks (lower, all caps,
    spaced, squashed, with or without the full stop)."""
    p = list(p)
    how = set()
    while len(p) > 1 and p[-1] in MODS:
        how.add(p.pop())
    if p and p[-1] == 'all' and 'caps' in how:
        p.pop()
    ws = [word_text(t) for t in p]
    s = ' '.join(ws)
    if 'squashed' in how or 'no' in how and 'spaces' in how:
        s = ''.join(ws)
    if 'caps' in how or 'upper' in how or 'capitals' in how:
        return s.upper()
    if 'lower' in how or 'lowercase' in how:
        return s.lower()
    if 'question' in how or p and p[0] in ('what', 'where', 'who', 'why', 'how', 'when', 'can', 'do', 'does', 'is', 'are', 'will', 'which', 'may'):
        end = '?'
    if 'exclamation' in how:
        end = '!'
    if 'no' in how and 'stop' in how or 'missing' in how:
        end = ''
    s = s[:1].upper() + s[1:]
    return s + end if s and s[-1] not in '.?!' else s


def fits(t, w=172):
    words = t.split()
    return t and len(t) <= 64 and all(width(x, 14) <= w - 24 for x in words)


def strip(t, col=None):
    """A sentence strip: lined paper with the sentence."""
    col = col or PAPER[h(t) % 4]
    return sent(t, col)


def things_in(p, skip=()):
    """Drawn things named in the slug, in order, no repeats."""
    out = []
    for i in range(len(p)):
        for j in (3, 2, 1):
            w = '_'.join(p[i:i + j])
            if i + j > len(p) or w in skip or len(w) < 3:
                continue
            d = drawn(w)
            if d and not text_card(d) and not d.startswith(('sentence', 'tutor', 'strip_', 'caption_', 'bubble_')) and d not in out:
                out.append(d)
                break
    return out


def thing_or(p, skip=()):
    t = things_in(p, skip)
    return t[0] if t else None


def book(title, inner=None, col=None):
    col = col or [RED, BLUE, DGREEN, PURPLE, ORANGE][h(title) % 5]
    o = S(100, 186, 70) + R(40, 14, 124, 168, col, rx=8) + R(40, 14, 16, 168, INK, rx=4, sw=0, extra='opacity=".25"')
    o += R(62, 26, 92, 54 if inner else 140, WHITE, rx=6, sw=4)
    sz = min(16, fit(title, 82, 16)) if ' ' not in title else 16
    lines = [title]
    if inner:
        o += boxed(wrap(title.split(), 10), 62, 26, 92, 54, sz, pad=4, inset=2)
        o += thing(inner, 108, 130, .4)
    else:
        o += boxed(wrap(title.split(), 10), 62, 26, 92, 140, 18, pad=6, inset=2)
    return o


def page(t, inner=None):
    o = S(100, 186, 90) + P('M14 40 Q57 30 100 44 Q143 30 186 40 V170 Q143 160 100 174 Q57 160 14 170 Z', WHITE)
    o += P('M100 44 V174', None, 4)
    if inner:
        o += thing(inner, 57, 104, .38)
        o += boxed(wrap(t.split(), 8), 108, 52, 72, 110, 14, pad=4, inset=2) if t else ''
    else:
        o += boxed(wrap(t.split(), 8), 22, 52, 72, 110, 14, pad=4, inset=2)
        o += ''.join(P(f'M112 {y} H176', None, 3, 'opacity=".35"') for y in range(70, 160, 18))
    return o


def bubble(t, who='girl', inner=None):
    o = S(100, 186, 70) + bubble_say(12, 10, 176, 84, (60, 120))
    if inner and not t:
        o += thing(inner, 100, 52, .36)
    else:
        o += boxed(wrap(t.split(), 19), 12, 10, 176, 84, 18, pad=8, inset=2)
    return o + who_(who, 46, 190, .46, face='open')


def sign(t, post=True):
    o = S(100, 186, 50) + (R(94, 96, 12, 90, BROWN, rx=3) if post else '')
    return o + R(20, 24, 160, 80, '#EAF6FF' if h(t) % 2 else '#FFF6D8', rx=10, sw=6) + boxed(wrap(t.split(), 17), 20, 24, 160, 80, 20, pad=8, inset=2)


def poster(t, inner=None):
    col = PAPER[h(t) % 4]
    o = S(100, 188, 70) + R(26, 10, 148, 176, col, rx=6) + C(100, 18, 4, RED, 2)
    o += boxed(wrap(t.split(), 15), 30, 22, 140, 52, 18, pad=4, inset=2)
    if inner:
        o += thing(inner, 100, 128, .5)
    return o


def caption(t, inner):
    o = S(100, 188, 84) + R(26, 10, 148, 116, WHITE, rx=8, sw=6) + thing(inner, 100, 68, .5)
    return o + R(14, 134, 172, 52, '#FFF6D8', rx=10) + boxed(wrap(t.split(), 19), 14, 134, 172, 52, 16, pad=4, inset=2)


def glyph(t, col=None):
    col = col or PAPER[h(t) % 4]
    return S(100, 186, 70) + R(34, 24, 132, 152, col, rx=16) + text(t, 100, 100 + 34, min(96, fit(t, 110, 96)))


def comic(panels):
    """A comic strip: up to three panels, each one drawn thing or words."""
    n = len(panels)
    w = 176 / n
    o = S(100, 160, 92)
    for i, x in enumerate(panels):
        x0 = 12 + i * w
        o += R(round(x0, 1), 50, round(w - 6, 1), 100, WHITE, rx=6, sw=5)
        o += thing(x, x0 + (w - 6) / 2, 100, .4 * 3 / max(n, 3))
    return o


def person_of(t):
    if t in KIDNAMES:
        return 'kid', t
    if t in GROWN:
        return 'grown', GROWN[t]
    if t in ONE:
        return 'kid', {'girl': 'girl', 'boy': 'boy'}.get(t, t)
    if t in GROUP:
        return 'group', t
    return None


def pose_of(p):
    kw = {}
    for key, v in POSE:
        if any(t.startswith(key) for t in p):
            for k, val in v.items():
                kw.setdefault(k, val)
    return kw


def held_of(p):
    for key, d in HELD.items():
        if any(t.startswith(key) for t in p) and has(d):
            return has(d)
    return None


def person_scene(p):
    """<who>_<doing>[_<thing>]: the person (or two children) doing it,
    holding or beside the thing named."""
    who = person_of(p[0])
    if not who:
        return None
    kind, name = who
    rest = p[1:]
    kw = pose_of(rest)
    held = held_of(rest)
    verbs = {t for t in rest if any(t.startswith(k) for k, _ in POSE)}
    other = [t for t in things_in([t for t in rest if t not in verbs]) if t != held]
    big = other[0] if other else None
    o = ''
    if kind == 'group':
        o += S(100, 186, 90)
        if big:
            o += thing(big, 150, 96, .42)
        xs = (40, 92) if big else (64, 136)
        for i, x in enumerate(xs):
            c = ['zola', 'sipho', 'thandi'][i]
            k2 = dict(kw)
            if held and i == 0:
                o += holding(c, held, x, 184, .5, arms='hold', ts=.24, **{k: v for k, v in k2.items() if k != 'arms'})
            else:
                o += who_(c, x, 184, .5, **k2)
        return o
    char = name if kind == 'grown' else None
    x = 54 if big else 100
    s = .7 if kind == 'kid' else .62
    o += S(100, 186, 80)
    if big:
        o += thing(big, 150, 112, .44)
    if kind == 'kid':
        from m01 import NAMES as N
        char = N.get(name, ['boy', 'girl', 'sipho', 'zola', 'neo', 'thandi', 'lebo', 'jabu'][h(name) % 8]) if name not in ('boy', 'girl') else name
        if name in KIDS:
            char = name
    if held:
        kw2 = {k: v for k, v in kw.items() if k != 'arms'}
        o += holding(char, held, x, 184, s, arms='hold', ts=.26, **kw2)
    else:
        o += who_(char, x, 184, s, **kw)
    return o


def literacy(sl):
    p = [t for t in sl.replace('-', '_').split('_') if t]
    if not p:
        return None
    f = p[0]
    rest = p[1:]
    # one letter or numeral, big: letter_b, capital_b, lower_b, num_2, numeral_2_correct
    if f in ('letter', 'capital', 'lower', 'small', 'num', 'numeral', 'digit', 'sound') and rest and len(rest[0]) <= 2:
        g_ = rest[0]
        g_ = g_.upper() if f == 'capital' else g_
        return glyph(g_)
    if len(p) <= 8 and all(len(t) == 1 for t in p) and len(p) > 1:
        return strip(' '.join(p))
    if f in ('sentence', 'sent', 'copy', 'print', 'strip', 'joined', 'write', 'say', 'phrase', 'line', 'text') and rest:
        if f == 'strip' and len(rest) in (2, 3) and all(has(t) for t in rest) and not set(rest) & STOPW:
            return comic([has(t) for t in rest])
        t = say(rest)
        return strip(t) if fits(t) else None
    if f in ('card', 'word', 'label', 'flash') and rest:
        k = '_'.join(rest)
        t = PUNCT[k] if k in PUNCT else say(rest, end='') if len(rest) > 1 else word_text(rest[0])
        return card_of(t) if fits(t) else None
    if f == 'name' and rest[:1] == ['card'] and rest[1:]:
        return card_of(' '.join(word_text(t) for t in rest[1:]))
    if f == 'question' and rest:
        t = say(rest, end='?')
        t = t if t.endswith('?') else t + '?'
        return strip(t, '#EAF6FF') if fits(t) else None
    if f in ('bubble', 'speech') and rest:
        t = say(rest)
        return bubble(t) if fits(t, 150) else None
    if f == 'caption' and rest:
        t = say(rest)
        inner = thing_or(rest)
        return caption(t, inner) if inner and fits(t) else (strip(t) if fits(t) else None)
    if f in ('title', 'cover') or p[:2] == ['book', 'cover']:
        r = p[2:] if p[:2] == ['book', 'cover'] else rest
        if not r:
            return None
        t = ' '.join(word_text(x) for x in r).title()
        return book(t, thing_or(r)) if len(t) <= 40 else None
    if f == 'page' and rest:
        inner = thing_or(rest)
        t = '' if inner and len(rest) <= 2 else say(rest)
        return page(t, inner) if fits(t or 'x') else None
    if f == 'sign' and rest:
        t = ' '.join(rest).upper()
        return sign(t) if len(t) <= 24 else None
    if f in ('poster', 'advert', 'notice', 'invite', 'menu') and rest:
        t = ' '.join(word_text(x) for x in rest).title()
        return poster(t, thing_or(rest)) if len(t) <= 30 else None
    if f in ('clue', 'riddle', 'idea', 'topic', 'news', 'reason', 'fact', 'opinion', 'answer', 'tip', 'rule', 'step',
             'talk', 'greeting', 'plan', 'instruction', 'note', 'message', 'feedback', 'comment') and rest:
        t = say(rest)
        if f in ('clue', 'riddle') and not t.endswith('?'):
            t = t[:-1] + '?' if t.endswith('.') else t
        return strip(t) if fits(t) else None
    return None


def fallback(sl):
    """Words or things left: two drawn things named in the slug, or the
    slug's words on a card."""
    p = [t for t in sl.split('_') if t]
    ts = things_in(p)
    if len(ts) >= 2 and len(p) <= 4:
        return pair(ts[0], ts[1], .46)
    if len(ts) == 1 and len(p) <= 3:
        o = S(100, 176, 70) + thing(ts[0], 100, 100, .72)
        if any(t in COL for t in p):
            from m01 import tint
            col = COL[[t for t in p if t in COL][0]]
            o = S(100, 176, 70) + g(100 - 72, 100 - 72, .72, tint(body(ts[0]), col))
        return o
    t = say(p, end='') if len(p) > 1 else p[0]
    return card_of(t) if fits(t) and len(p) <= 7 else None


for sl in TODO:
    if sl in lib.ALL or resolves(sl) or sl.startswith('tutor'):
        continue
    if not sl.replace('_', '').replace('-', '').isalnum() or sl != sl.lower():
        continue
    p = [t for t in sl.split('_') if t]
    try:
        pic = literacy(sl) or (person_scene(p) if p else None) or fallback(sl)
    except (KeyError, IndexError, ValueError, ZeroDivisionError, TypeError):
        pic = None
    if pic:
        art(sl, pic)
        lib.READ.add(sl)


def mini_cal(days, x=100, y=100, s=1):
    w = 44 * len(days)
    o = R(x - w / 2 * s, y - 40 * s, w * s, 80 * s, WHITE, rx=8, sw=5) + R(x - w / 2 * s, y - 40 * s, w * s, 22 * s, RED, rx=8, sw=5)
    return o + ''.join(text(d, x - w / 2 * s + (22 + 44 * i) * s, y + 20 * s, 12 * s) for i, d in enumerate(days))


def mangoes(n):
    o = S(100, 186, 90)
    for i in range(n):
        cx, cy = 28 + (i % 5) * 36, 40 + (i // 5) * 34 + (12 if n == 10 else 0) * (i // 5 + 1)
        o += E(cx, cy, 13, 11, '#F7B733', 3) + P(f'M{cx} {cy - 11} q4 -8 10 -6', None, 3, f'stroke="{DGREEN}"')
    return o


def hand(sl, pic):
    if sl in content.SLUGS and (sl not in lib.ALL or sl in lib.READ):
        lib.ALL.pop(sl, None)
        art(sl, pic)
        lib.READ.discard(sl)


hand('mangoes_10', mangoes(10))
hand('mangoes_20', mangoes(20))
hand('weekend_calendar', S(100, 160, 80) + mini_cal(['Sat', 'Sun'], 100, 100, 1.5))
hand('lwazi_calendar', S(100, 186, 90) + mini_cal(['Mon', 'Tue'], 140, 80, 1) + kid('lwazi', 56, 184, .6, arms='point'))
hand('number_chart_1_to_5', S(100, 150, 90) + tile_row(['1', '2', '3', '4', '5'], y=72, hgt=56, cols=[WHITE] * 5))
hand('ask_adult_help', S(100, 186, 90) + who_('teacher', 136, 184, .62) + kid('zola', 60, 184, .5, arms='wave', face='open'))

hand('show_and_tell_class', S(100, 186, 90) + holding('zola', 'ball', 60, 184, .56, arms='give', ts=.22) + who_('sipho', 150, 184, .44, arms='clap'))

# the tutor herself doing something, with no pack picture to hold
for sl in [x for x in TODO if x.startswith('tutor_') and x not in lib.ALL and not resolves(x)]:
    kw = pose_of(sl.split('_')[1:])
    if kw and len(sl.split('_')) == 2:
        art(sl, S(100, 186, 60) + who_('tutor', 100, 184, .8, **kw))


# tutor pictures added by these packs hold a picture from their own pack
import t09
for sl in TODO:
    if sl.startswith('tutor') and sl not in lib.ALL and not resolves(sl) and sl in content.TUTOR_CTX:
        for c in content.TUTOR_CTX[sl]:
            d = c if c in lib.ALL else drawn(c)
            if d and not d.startswith('tutor'):
                t09.T[sl] = d
                break
# a tutor slug with no pack picture: the nearest news / story picture the packs drew
for sl, d in (('tutor_vague_news', 'child_telling_news'),):
    if sl in content.SLUGS and not resolves(sl) and d in lib.ALL:
        t09.T[sl] = d
