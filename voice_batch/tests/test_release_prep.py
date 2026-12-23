"""lesson_release_prep.py: which speakers a lesson waits for before it is released."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lesson_release_prep as P  # noqa: E402

FIRST = [{"subject": "maths", "grades": [10, 11, 12]}]


def lesson(subject="maths", grade=10):
    return {"rel": f"{subject}/session/grade{grade}/term1/t/l", "grade": grade, "first": "t1", "second": "t2", "host": "a1"}


class SpeakersNeeded(unittest.TestCase):
    def test_first_classes_do_not_wait_for_a_host_without_a_voice(self):
        self.assertEqual(P.speakers_needed(lesson(), {"t1": {}}, FIRST), ["t1", "t2"])

    def test_a_host_with_a_voice_is_waited_for(self):
        self.assertEqual(P.speakers_needed(lesson(), {"t1": {}, "a1": {}}, FIRST), ["t1", "t2", "a1"])

    def test_a_tutor_without_a_voice_always_holds_the_lesson(self):
        self.assertIn("t2", P.speakers_needed(lesson(), {}, FIRST))

    def test_every_other_class_waits_for_everybody(self):
        for other in (lesson(grade=9), lesson(subject="physics")):
            self.assertEqual(P.speakers_needed(other, {"t1": {}}, FIRST), ["t1", "t2", "a1"])


if __name__ == "__main__":
    unittest.main()
