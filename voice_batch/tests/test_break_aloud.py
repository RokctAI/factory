"""The class's questions are read aloud between a lesson's two parts."""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lesson_audio as A  # noqa: E402
import lesson_lines as L  # noqa: E402

RATE = 1000
LESSONS = Path(os.environ.get("LESSONS_CHECKOUT", "/nonexistent"))


def pcm(seconds):
    return b"\1\0" * round(seconds * RATE)


class Join(unittest.TestCase):
    LEN = {"s0": 3, "s1": 2, "s2": 4, "q1": 1, "a1": 2, "q2": 1.5, "a2": 2.5}

    def join(self, second_from, beats):
        return A.join(["s0", "s1", "s2"], second_from, beats, lambda k: pcm(self.LEN[k]), RATE)

    def test_questions_and_answers_sit_between_the_parts(self):
        chunks, t = self.join(2, [("q1", "a1"), ("q2", "a2")])
        seg, brk = t["segments"], t["break"]
        self.assertEqual((seg[0], seg[1]), ({"start": 0.0, "end": 3.0}, {"start": 3.0, "end": 5.0}))
        self.assertEqual(brk["start"], 5 + A.BREAK_LEAD_S)
        self.assertEqual(brk["beats"][0], {"ask_seconds": 1 + A.ASK_GAP_S, "answer_seconds": 2 + A.ANSWER_GAP_S})
        length = sum(b["ask_seconds"] + b["answer_seconds"] for b in brk["beats"])
        self.assertAlmostEqual(seg[2]["start"], brk["start"] + length, places=3)
        self.assertAlmostEqual(sum(map(len, chunks)) / 2 / RATE, seg[2]["end"], places=3)

    def test_without_questions_the_parts_follow_each_other(self):
        _c, t = self.join(2, [])
        self.assertNotIn("break", t)
        self.assertEqual(t["segments"][2], {"start": 5.0, "end": 9.0})


@unittest.skipUnless((LESSONS / "school").is_dir() and os.environ.get("TEAM_ROOT"), "needs the lessons and agent repos")
class RealLessons(unittest.TestCase):
    def test_every_spoken_question_has_its_answer_and_a_line_on_the_board(self):
        rel, _lm, _ar = L._import_release(LESSONS)
        n = 0
        for f in L.discover(LESSONS):
            r = L.roles(LESSONS, f)
            pairs = A.break_keys(LESSONS, r)
            if not r["second"]:
                self.assertEqual(pairs, [])
                continue
            board = rel.extract_session_break_questions((f / "assistant_qa_transcript.md").read_text("utf-8"))
            self.assertEqual(len(pairs), len(board), r["rel"])
            self.assertTrue(pairs, r["rel"])
            n += 1
        self.assertGreater(n, 1000)


if __name__ == "__main__":
    unittest.main()
