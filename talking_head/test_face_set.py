"""A set is what the app plays: frames that start and stop on the portrait, and no line without its picture.
  python3 -m unittest discover -s talking_head -p 'test_*.py'   (needs numpy and pillow)"""
import contextlib, io, json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import face_set


def frames(d, n=12, ends_on=90):
    """A grey portrait with a light patch that wanders and comes back."""
    os.makedirs(d)
    def pic(at, grey=90):
        a = np.full((64, 48, 3), grey, np.uint8); a[30:36, 10 + at:20 + at] = 200; return Image.fromarray(a)
    pic(0).save(os.path.join(d, 'base.png'))
    for i in range(n):
        pic(min(i, n - 1 - i), ends_on if i == n - 1 else 90).save(os.path.join(d, f'f_{i:05d}.png'))


def quiet(f, *a):
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*a)


class FaceSet(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup)
        self.f, self.s = os.path.join(self.t.name, 'f'), os.path.join(self.t.name, 'set')

    def test_a_line_and_its_set(self):
        frames(self.f)
        quiet(face_set.line, self.f, self.s, 'greetings/01', 48)
        quiet(face_set.whole_set, self.s)
        with open(os.path.join(self.s, 'greetings/01.json')) as j:
            self.assertEqual(json.load(j), {'fps': 25, 'frames': 12})
        im = Image.open(os.path.join(self.s, 'greetings/01.webp')); self.addCleanup(im.close); ms = 0
        for i in range(im.n_frames):
            im.seek(i); im.load(); ms += im.info['duration']
        self.assertEqual(ms, 12 * 40)                       # the app goes by these times
        with open(os.path.join(self.s, 'face.json')) as j:
            self.assertEqual(json.load(j), {'size': [48, 64], 'base': 'base.webp', 'moving': True, 'lines': ['greetings/01']})
        self.assertTrue(os.path.exists(os.path.join(self.s, 'made_with.json')))

    def test_a_line_that_does_not_end_on_the_portrait_is_refused(self):
        frames(self.f, ends_on=120)
        with self.assertRaisesRegex(SystemExit, 'last frame is not the portrait'):
            quiet(face_set.line, self.f, self.s, 'greetings/01', 48)
        self.assertFalse(os.path.exists(self.s))

    def test_no_set_with_a_line_that_lost_its_picture(self):
        frames(self.f)
        quiet(face_set.line, self.f, self.s, 'greetings/01', 48)
        os.remove(os.path.join(self.s, 'greetings/01.webp'))
        with self.assertRaisesRegex(SystemExit, 'greetings/01'):
            quiet(face_set.whole_set, self.s)
        self.assertFalse(os.path.exists(os.path.join(self.s, 'made_with.json')))


class Plan(unittest.TestCase):
    def test_only_members_with_a_voice_are_drawn(self):
        import plan_faces
        with tempfile.TemporaryDirectory() as t:
            a, v = os.path.join(t, 'a'), os.path.join(t, 'v')
            with open(a, 'w') as f:
                f.write('\n'.join(f'lms/team/tutors/CAPS/{p}/{x}' for p in ('tutor_001', 'tutor_002')
                                  for x in (plan_faces.CARD, 'greetings/01.md', 'signoffs/01.md')))
            with open(v, 'w') as f:
                f.write('voices/team/tutors/CAPS/tutor_001/greetings/01.m4a')
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                plan_faces.main(a, v, 'all')
        self.assertEqual(json.loads(out.getvalue()), {'draw': [{'persona': 'tutor_001', 'line': 'greetings/01'}], 'personas': ['tutor_001']})


if __name__ == '__main__':
    unittest.main()
