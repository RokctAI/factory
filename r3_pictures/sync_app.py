#!/usr/bin/env python3
"""Put a build's new pictures into the app (RokctAI/agent lms/dart).

Reads the R-3 activity packs, works out every picture slug they put on
screen (the same rule as the app's test/r3_picture_test.dart), and makes
the app show a drawing for each one:

  - copies the build's SVGs that a pack needs into templates/assets/r3_pictures
  - rewrites kR3Drawn (from the folder), and adds the build's aliases and
    tutor pictures that a pack needs to kR3PictureAlias / kR3TutorThing
  - rewrites test/r3_pack_picture_slugs.json from the packs

Then it lists every pack slug that still has no drawing and exits 1 when
there is one (they need a hand drawing in draw/).

  python3 r3_pictures/sync_app.py --packs ../lessons/school/curriculum/CAPS \\
      --build /tmp/r3_pictures_out --manifest /tmp/r3_pictures.json \\
      --agent ../agent

Python 3.9+, standard library only.
"""
import argparse
import json
import os
import re
import shutil
import sys

ART = 'lms/dart/lib/src/common/presentation/pages/r3/widgets/r3_picture_art.dart'
SVGS = 'lms/dart/templates/assets/r3_pictures'
SLUGS = 'lms/dart/test/r3_pack_picture_slugs.json'
# kR3CountUnit in r3_picture.dart: groups counted one person at a time
COUNT_UNIT = {'family', 'families', 'people', 'children', 'kids', 'friends'}
NUMW = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']


def pictures_of(p):
    """Every picture slug a pack can put on screen (r3_picture_test.dart)."""
    out = set()

    def add(v):
        if isinstance(v, str) and v.strip():
            out.add(v)
    show = p.get('show')
    if isinstance(show, dict):
        add(show.get('image'))
    for im in p.get('images') or []:
        add(im)
    if not isinstance(show, dict) or show.get('image') is None:
        if not p.get('images'):
            add(p['id'].split('.')[-1])
    b = p.get('beat_the_tutor')
    if isinstance(b, dict):
        add(b.get('image') or 'tutor')
        add(b.get('answer'))
    for r in p.get('rounds') or []:
        t = r.get('type')
        if t in ('listen_tap', 'story_tap', 'count_tap', 'what_next'):
            for x in r.get('options') or []:
                add(x)
        if t in ('listen_tap', 'count_tap', 'say_it'):
            add(r.get('image'))
        if t == 'what_next':
            for x in r.get('sequence') or []:
                add(x)
        if t == 'say_it' and r.get('image') is None and r.get('accept'):
            add(r['accept'][0])
        if t == 'match_sort':
            for gname in r.get('groups') or []:
                add(gname[4:] if gname.startswith('not_') else gname)
            for it in r.get('items') or []:
                add(it.get('image'))
        if t == 'blend':
            for x in (r.get('sounds') or []) + (r.get('options') or []):
                add(x)
    return out


def pack_slugs(root):
    by = {}
    for dp, _, fs in os.walk(root):
        if 'r3_packs' not in dp:
            continue
        for fn in fs:
            if not fn.endswith('.json'):
                continue
            try:
                with open(os.path.join(dp, fn), encoding='utf-8') as f:
                    p = json.load(f)
            except (OSError, ValueError):
                continue
            if isinstance(p, dict) and 'id' in p and 'grade' in p:
                by.setdefault(str(p['grade']), set()).update(pictures_of(p))
    return {g: sorted(v) for g, v in sorted(by.items())}


def dart_block(src, name):
    i = src.index(name)
    return i, src.index('};', i) + 2


def dart_str(s):
    return "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"


def parse_map(block):
    return {a.replace("\\'", "'"): b.replace("\\'", "'") for a, b in
            re.findall(r"'((?:[^'\\]|\\.)*)'\s*:\s*'((?:[^'\\]|\\.)*)'", block)}


class App:
    """The app's slug -> drawing rule (R3PictureSpec.of in r3_picture.dart)."""

    def __init__(self, drawn, alias, tutor):
        self.D, self.A, self.T = drawn, alias, tutor

    def hit(self, w):
        a = self.A.get(w, w)
        return a if a in self.D else None

    def drawn_for(self, w):
        h = self.hit(w)
        if h:
            return h
        if len(w) > 4 and w.endswith('ies') and self.hit(w[:-3] + 'y'):
            return self.hit(w[:-3] + 'y')
        if len(w) > 4 and w.endswith('es') and self.hit(w[:-2]):
            return self.hit(w[:-2])
        if len(w) > 3 and w.endswith('s'):
            return self.hit(w[:-1])
        return None

    def drawing(self, slug):
        s = slug.strip().lower()
        s = self.A.get(s, s)
        d = self.drawn_for(s)
        if d:
            return d
        p = s.split('_')
        if p[0] == 'tutor':
            if 'tutor' not in self.D:
                return None
            if s in self.T:
                return self.drawing(self.T[s])
            for i in range(1, len(p)):
                d = self.drawing('_'.join(p[i:]))
                if d:
                    return d
            return None
        if len(p) >= 2 and p[-1] in NUMW:
            base = '_'.join(p[:-1])
            if base in COUNT_UNIT:
                return None  # counted in single people (emoji), never a drawing
            return self.drawn_for(base)
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--packs', required=True, help='folder holding the r3_packs (RokctAI/lessons school/curriculum/CAPS)')
    ap.add_argument('--build', required=True, help="build.py --out folder")
    ap.add_argument('--manifest', required=True, help='build.py --manifest file')
    ap.add_argument('--agent', required=True, help='RokctAI/agent checkout')
    ap.add_argument('--check', action='store_true', help='change nothing; exit 1 when a pack slug would have no drawing')
    a = ap.parse_args()

    slugs = pack_slugs(a.packs)
    need = sorted({s for v in slugs.values() for s in v})
    with open(a.manifest, encoding='utf-8') as f:
        man = json.load(f)
    art_path = os.path.join(a.agent, ART)
    with open(art_path, encoding='utf-8') as f:
        src = f.read()
    svgdir = os.path.join(a.agent, SVGS)
    have = {f[:-4] for f in os.listdir(svgdir) if f.endswith('.svg')}
    built = {f[:-4] for f in os.listdir(a.build) if f.endswith('.svg')}
    alias = parse_map(src[slice(*dart_block(src, 'const Map<String, String> kR3PictureAlias'))])
    tutor = parse_map(src[slice(*dart_block(src, 'const Map<String, String> kR3TutorThing'))])

    # What the app would show with everything the build offers.
    full = App(have | built, {**man.get('alias', {}), **alias}, {**man.get('tutor_thing', {}), **tutor})
    now = App(have, alias, tutor)
    add_svg, add_alias, add_tutor = set(), {}, {}
    for s in need:
        if now.drawing(s):
            continue
        d = full.drawing(s)
        if not d:
            continue
        # walk the chain the app will take and keep only the links it needs
        k = s.strip().lower()
        if k in full.A and k not in alias:
            add_alias[k] = full.A[k]
        q = k.split('_')
        if q[0] == 'tutor' and k in full.T and k not in tutor:
            add_tutor[k] = full.T[k]
            tgt = full.T[k]
            if tgt in full.A and tgt not in alias:
                add_alias[tgt] = full.A[tgt]
        add_svg.add(d)
    for k, v in list(add_alias.items()):
        if v not in have | built:
            del add_alias[k]
    # a tutor slug with a drawing of its own is not a tutor-holds picture
    for k in list(add_tutor):
        if k in have | add_svg:
            del add_tutor[k]
    final = App(have | add_svg, {**alias, **add_alias}, {**tutor, **add_tutor})
    left = sorted(s for s in need if not final.drawing(s))
    print(f'{len(need)} pack pictures; {len(add_svg)} new drawings, {len(add_alias)} new aliases, '
          f'{len(add_tutor)} new tutor pictures; {len(left)} still without a drawing')
    for s in left:
        print('  no drawing:', s)
    if a.check:
        return 1 if left else 0

    for d in sorted(add_svg):
        if d not in have:
            shutil.copy(os.path.join(a.build, d + '.svg'), os.path.join(svgdir, d + '.svg'))
    drawn = sorted(f[:-4] for f in os.listdir(svgdir) if f.endswith('.svg'))
    i, j = dart_block(src, 'const Set<String> kR3Drawn')
    src = src[:i] + 'const Set<String> kR3Drawn = {\n' + ''.join(f'  {dart_str(d)},\n' for d in drawn) + '};' + src[j:]
    for name, old, new in (('kR3PictureAlias', alias, add_alias), ('kR3TutorThing', tutor, add_tutor)):
        m = {**old, **new}
        i, j = dart_block(src, f'const Map<String, String> {name}')
        src = src[:i] + f'const Map<String, String> {name} = {{\n' + ''.join(
            f'  {dart_str(k)}: {dart_str(m[k])},\n' for k in sorted(m)) + '};' + src[j:]
    with open(art_path, 'w', encoding='utf-8') as f:
        f.write(src)
    with open(os.path.join(a.agent, SLUGS), 'w', encoding='utf-8') as f:
        json.dump(slugs, f, indent=2, ensure_ascii=False)
        f.write('\n')
    return 1 if left else 0


if __name__ == '__main__':
    sys.exit(main())
