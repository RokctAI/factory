"""Each lesson part keeps its own unfinished takes between runs."""
import json
import shutil
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ci"))
import audio_work as W  # noqa: E402

A, B, C = [("a/x", "A/tutor_001")], [("b/x", "B/tutor_001")], [("c/x", "C/tutor_001")]


class FakeGh:
    """The audio-work pre-release as a folder."""

    def __init__(self, root: Path, exists=True):
        self.root, self.exists = root, exists

    def __call__(self, *args):
        ok = SimpleNamespace(returncode=0, stdout="")
        bad = SimpleNamespace(returncode=1, stdout="")
        what = args[1]
        if what == "create":
            self.exists = True
        elif not self.exists:
            return bad
        elif what == "view":
            ok.stdout = json.dumps({"assets": [{"name": p.name} for p in self.root.iterdir()]})
        elif what == "download":
            src = self.root / args[args.index("--pattern") + 1]
            if not src.is_file():
                return bad
            shutil.copy(src, args[args.index("--dir") + 1])
        elif what == "upload":
            shutil.copy(args[3], self.root)
        elif what == "delete-asset":
            (self.root / args[3]).unlink()
        return ok


class AudioWork(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = Path(t.name)
        (self.d / "release").mkdir()
        self.gh = FakeGh(self.d / "release")
        for name, new in (("gh", self.gh), ("time", mock.Mock())):
            p = mock.patch.object(W, name, new)
            p.start()
            self.addCleanup(p.stop)

    def take(self, work: str, folder: str, text="t"):
        f = self.d / work / folder / "shift0/chunk-1/state.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)

    def names(self):
        return {p.name for p in (self.d / "release").iterdir()}

    def test_two_jobs_of_one_persona_keep_both_their_takes(self):
        self.take("job1", "A/tutor_001")
        self.take("job2", "B/tutor_001")
        W.save(A, "tutor_001", self.d / "job1")
        W.save(B, "tutor_001", self.d / "job2")
        W.restore(A + B, "tutor_001", self.d / "next")
        for x in "AB":
            self.assertTrue((self.d / f"next/{x}/tutor_001/shift0/chunk-1/state.json").is_file())

    def test_a_finished_part_drops_its_own_file_only(self):
        self.take("job1", "A/tutor_001")
        self.take("job1", "B/tutor_001")
        W.save(A + B, "tutor_001", self.d / "job1")
        shutil.rmtree(self.d / "job1/A/tutor_001/shift0")
        W.save(A, "tutor_001", self.d / "job1")
        self.assertEqual(self.names(), {W.asset_name("tutor_001", "b/x")})

    def test_the_old_file_gives_only_this_jobs_lessons_and_stays(self):
        self.take("old", "A/tutor_001")
        self.take("old", "B/tutor_001")
        with tarfile.open(self.d / "release" / W.legacy_name("tutor_001"), "w:gz") as t:
            t.add(self.d / "old", arcname=".")
        W.restore(A, "tutor_001", self.d / "next")
        self.assertTrue((self.d / "next/A/tutor_001/shift0/chunk-1/state.json").is_file())
        self.assertFalse((self.d / "next/B").exists())
        self.assertEqual(self.names(), {W.legacy_name("tutor_001")})

    def test_its_own_file_wins_over_the_old_one(self):
        self.take("old", "A/tutor_001", "old")
        with tarfile.open(self.d / "release" / W.legacy_name("tutor_001"), "w:gz") as t:
            t.add(self.d / "old", arcname=".")
        self.take("job1", "A/tutor_001", "new")
        W.save(A, "tutor_001", self.d / "job1")
        W.restore(A, "tutor_001", self.d / "next")
        self.assertEqual((self.d / "next/A/tutor_001/shift0/chunk-1/state.json").read_text(), "new")

    def test_nothing_saved_yet_is_fine_and_the_release_is_made(self):
        self.gh.exists = False
        self.assertEqual(W.restore(C, "tutor_001", self.d / "next"), 0)
        self.take("job1", "C/tutor_001")
        self.assertEqual(W.save(C, "tutor_001", self.d / "job1"), 0)
        self.assertEqual(self.names(), {W.asset_name("tutor_001", "c/x")})


if __name__ == "__main__":
    unittest.main()
