"""lesson_recheck.py: what a second, bigger speech model heard differently."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lesson_recheck as C  # noqa: E402

try:
    from rokct_media.text.norm import maths_match  # noqa: F401
    HAVE_MEDIA = True
except ImportError:
    HAVE_MEDIA = False


class Record(unittest.TestCase):
    def test_a_new_model_starts_a_new_record(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / C.RECHECK
            C.save(p, "medium.en", "intro", {"errors": 0})
            C.save(p, "medium.en", "seg00", {"errors": 1})
            self.assertEqual(set(json.loads(p.read_text())["clips"]), {"intro", "seg00"})
            C.save(p, "large", "intro", {"errors": 0})
            self.assertEqual(set(json.loads(p.read_text())["clips"]), {"intro"})


@unittest.skipUnless(HAVE_MEDIA, "needs rokct-media with maths_match")
class Differences(unittest.TestCase):
    def test_a_changed_sign_is_marked(self):
        (d,) = C.differences("so x plus 3 is the root", "so x minus 3 is the root")
        self.assertTrue(d["maths"])
        self.assertIn("plus 3", d["said"])

    def test_spelling_sound_and_names_are_not_differences(self):
        self.assertEqual(C.differences("to the fourth, half a surd", "to the 4th, half a cert"), [])
        self.assertEqual(C.differences("Hello Thandi here", "Hello Tandy here", [["Thandi", "Thandi"]]), [])

    def test_a_misheard_word_is_a_difference_but_not_maths(self):
        (d,) = C.differences("the ladder is long", "the latter is long")
        self.assertFalse(d["maths"])

    def test_result(self):
        r = C.result({"sha256": "h", "text": "n is not 7", "wild": []}, "n is 7")
        self.assertEqual((r["errors"], r["maths_ok"], len(r["differences"])), (1, False, 1))


if __name__ == "__main__":
    unittest.main()
