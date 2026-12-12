"""render_rounds resumes a budget-stopped part from its saved round."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run as R  # noqa: E402


class Budget:
    def __init__(self, rounds_allowed):
        self.n = rounds_allowed

    def allows(self, _n=0):
        self.n -= 1
        return self.n >= 0

    def record(self, *_):
        pass

    def elapsed(self):
        return 0.0


class ResumeTakes(unittest.TestCase):
    def test_second_run_resumes_at_saved_round(self):
        items = [{"id": "L#p/seg01", "render_text": ["One.", "Two."]}]
        rendered = []

        def fake_run(cmd, check=True):
            work = Path(cmd[-1])
            jobs = json.loads((work / "jobs.json").read_text())
            rendered.extend((j["key"], j["seed"]) for j in jobs)
            for j in jobs:
                Path(j["out"]).parent.mkdir(parents=True, exist_ok=True)
                Path(j["out"]).write_bytes(b"x")
            (work / "results.json").write_text(json.dumps(
                [{"id": "L#p/seg01", "status": "fail", "lacking": [{"key": "L#p/seg01#2"}]}]))

        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(R, "engine_commands", lambda work, *a: [["x", str(work)]]), \
                mock.patch.object(R.subprocess, "run", fake_run):
            work = Path(d)
            args = SimpleNamespace(seed_rounds=([1], [2], [3]), budget=Budget(1))
            out = R.render_rounds(items, work, None, None, args, "t")
            self.assertEqual(out[0]["status"], "remaining")
            self.assertEqual(rendered, [("L#p/seg01#1", 1), ("L#p/seg01#2", 1)])
            rendered.clear()
            args.budget = Budget(1)
            R.render_rounds(items, work, None, None, args, "t")
            self.assertEqual(rendered, [("L#p/seg01#2", 2)])


if __name__ == "__main__":
    unittest.main()
