"""Turn a drawn line into what the app plays, and a member's lines into one set.

  python face_set.py line <frames dir> <set dir> <category>/<line> [--width 240]
      writes <set dir>/<category>/<line>.webp   the moving picture, 25 frames a second, no sound
             <set dir>/<category>/<line>.json   fps, frames
             <set dir>/base.webp                the still portrait every line starts and stops on
  python face_set.py set <set dir>
      writes <set dir>/face.json                size, base, line list
             <set dir>/made_with.json           drawn with the tools of README.md, which all allow
                                                business use; the server gives a pupil no set without it
The app drives the frames by the clock of the line's own audio."""
import os, sys, json, glob, argparse
import numpy as np
from PIL import Image

TOOLS = '2027-01b'   # README.md, "Engines and their licences"; move it when that table changes
FPS = 25


def small(path, w, h):
    with Image.open(path) as im:
        return im.convert('RGB').resize((w, h), Image.LANCZOS)


def size_of(path):
    with Image.open(path) as im:
        return list(im.size)


def save(path, what, **how):
    with open(path, 'w') as f:
        json.dump(what, f, **how)


def line(frames_dir, set_dir, name, width):
    files = sorted(glob.glob(os.path.join(frames_dir, 'f_*.png')))
    if not files:
        raise SystemExit('no frames found')
    w, h = width, width * 4 // 3
    base = small(os.path.join(frames_dir, 'base.png'), w, h)
    for f, what in ((files[0], 'first'), (files[-1], 'last')):
        # else the face jumps when the app goes from the still portrait to the line, or back
        off = float(np.abs(np.asarray(small(f, w, h), float) - np.asarray(base, float)).mean())
        if off > 2:
            raise SystemExit(f'{name}: the {what} frame is not the portrait (off by {off:.1f})')
    out = os.path.join(set_dir, name); os.makedirs(os.path.dirname(out), exist_ok=True)
    ims = [small(f, w, h) for f in files]
    ims[0].save(out + '.webp', save_all=True, append_images=ims[1:], duration=1000 // FPS, loop=1, quality=55, method=6)
    save(out + '.json', {'fps': FPS, 'frames': len(files)}, separators=(',', ':'))
    base.save(os.path.join(set_dir, 'base.webp'), quality=85, method=6)
    print(f'{name}: {len(files)} frames, {os.path.getsize(out + ".webp") / 1024:.0f} KB')


def whole_set(set_dir):
    lines = sorted(os.path.relpath(p, set_dir)[:-5].replace(os.sep, '/') for p in glob.glob(os.path.join(set_dir, '*', '*.json')))
    gone = [l for l in lines if not os.path.exists(os.path.join(set_dir, l + '.webp'))]
    if not lines or gone:
        raise SystemExit('no lines found' if not lines else f'no moving picture for {", ".join(gone)}')
    size = size_of(os.path.join(set_dir, 'base.webp'))
    for l in lines:
        if size_of(os.path.join(set_dir, l + '.webp')) != size:
            raise SystemExit(f'{l} has another size than the portrait')
    save(os.path.join(set_dir, 'face.json'), {'size': size, 'base': 'base.webp', 'moving': True, 'lines': lines}, indent=1)
    save(os.path.join(set_dir, 'made_with.json'), {'tools': TOOLS})
    kb = sum(os.path.getsize(p) for p in glob.glob(os.path.join(set_dir, '**', '*'), recursive=True) if os.path.isfile(p)) / 1024
    print(f'{len(lines)} lines, {kb:.0f} KB in all')


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest='what', required=True)
    l = sub.add_parser('line'); l.add_argument('frames_dir'); l.add_argument('set_dir'); l.add_argument('name'); l.add_argument('--width', type=int, default=240)
    s = sub.add_parser('set'); s.add_argument('set_dir')
    a = ap.parse_args()
    line(a.frames_dir, a.set_dir, a.name, a.width) if a.what == 'line' else whole_set(a.set_dir)


if __name__ == '__main__':
    main()
