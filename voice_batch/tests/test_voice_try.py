"""voice_try.py: which recording it takes, and where it cuts the reference."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import voice_try as V  # noqa: E402

try:
    import numpy as np
except ImportError:
    np = None


class FindRecording(unittest.TestCase):
    def folder(self, *names):
        d = Path(tempfile.mkdtemp())
        for n in names:
            (d / n).write_bytes(b"x")
        return d

    def test_the_one_named_after_the_character(self):
        d = self.folder("README.md", "John Petersen.m4a", "thandi.ogg")
        self.assertEqual(V.find_recording(d, "John Petersen").name, "John Petersen.m4a")
        self.assertEqual(V.find_recording(self.folder("john.opus", "thandi.ogg"), "John Petersen").name, "john.opus")

    def test_a_voice_note_with_its_own_name_when_it_is_the_only_one(self):
        d = self.folder("README.md", "PTT-20261223-WA0001.opus")
        self.assertEqual(V.find_recording(d, "John Petersen").suffix, ".opus")

    def test_never_guesses_or_names_the_file(self):
        for names in (("a.ogg", "b.ogg"), ("README.md",)):
            with self.assertRaises(V.TryError) as c:
                V.find_recording(self.folder(*names), "John Petersen")
            self.assertNotIn(".ogg", str(c.exception))


@unittest.skipIf(np is None, "numpy not installed")
class BestStretch(unittest.TestCase):
    def talk(self, *parts):
        """Loudness per frame: (seconds, dB) pieces."""
        return np.concatenate([np.full(int(s / V.FRAME_S), float(db)) for s, db in parts])

    def test_cuts_in_pauses_and_avoids_the_long_gap(self):
        sentence = [(3.6, -22), (0.4, -60)]
        db = self.talk(*sentence * 3, (4.0, -60), *sentence * 8)
        s, e = V.best_stretch(db)
        self.assertGreaterEqual((e - s) * V.FRAME_S, V.REF_MIN)
        self.assertLessEqual((e - s) * V.FRAME_S, V.REF_MAX)
        self.assertGreaterEqual(s * V.FRAME_S, 15.5)

    def test_too_short_a_recording_is_refused(self):
        with self.assertRaises(V.TryError):
            V.best_stretch(self.talk((3.6, -22), (0.4, -60), (3.6, -22)))


if __name__ == "__main__":
    unittest.main()
