"""The voice jobs install the versions in constraints.txt, never the newest of everything.

torch 2.16 (2026-12-16) stopped every Lesson audio run for a week because the
jobs installed whatever was newest that day."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONSTRAINTS = ROOT / "voice_batch/constraints.txt"
JOBS = ("lesson_audio", "voice_batch", "pronunciation_audition", "ab_style", "voice_try", "media_parity", "radio_ads")


def pins() -> dict:
    return dict(l.split("==") for l in CONSTRAINTS.read_text(encoding="utf-8").split("\n")
                if l and not l.startswith("#"))


class PinnedVersions(unittest.TestCase):
    def test_torch_is_the_pinned_one_in_every_voice_job(self):
        want = f"pip install torch=={pins()['torch']} torchaudio=={pins()['torchaudio']} --index-url"
        for job in JOBS:
            text = (ROOT / f".github/workflows/{job}.yml").read_text(encoding="utf-8")
            with self.subTest(job=job):
                self.assertIn(want, text)
                self.assertIsNone(re.search(r"pip install[^\n]*\btorch(?!==)\s", text))

    def test_every_other_install_takes_the_constraints(self):
        for job in JOBS:
            text = (ROOT / f".github/workflows/{job}.yml").read_text(encoding="utf-8")
            for line in text.split("\n"):
                if re.search(r"pip install .*(requirements\.txt|VibeVoice\"|python -m pip install \"rokct-media)", line):
                    with self.subTest(job=job, line=line.strip()[:60]):
                        self.assertIn("-c voice_batch/constraints.txt", line)

    def test_what_the_requirements_name_is_pinned(self):
        have = pins()
        for f in ("voice_batch/requirements.txt",):
            for line in (ROOT / f).read_text(encoding="utf-8").split("\n"):
                if line and not line.startswith("#"):
                    name = re.split(r"[<>=]", line)[0].strip().lower().replace("_", "-")
                    with self.subTest(name=name):
                        self.assertIn(name, have)


if __name__ == "__main__":
    unittest.main()
