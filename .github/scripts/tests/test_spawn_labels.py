#!/usr/bin/env python3
# Licensed under the MIT License.
# Copyright 2026 ROKCT INTELLIGENCE (PTY) LTD
"""Unit tests for .github/scripts/spawn_labels.py and the storage kind.

A storage repo (the `storage` label, Sticks queue item 106) must come out
private, seeded from templates/storage/ only, with no Build v0 issue and no
roadmap hand-off. Before this, audit-logs and platform-backups were spawned
as apps and each got a Build v0 issue an agent could start "building" from.

Three layers are pinned here: the label rules, the real storage template,
and the wiring in app_spawn.yml / app_create.yml (read as text, stdlib only).

Run from the repo root:
    python3 -m unittest discover -s .github/scripts/tests -v
"""

import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import seed_app_repo  # noqa: E402
import spawn_labels  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[3]
WORKFLOWS = REPO_ROOT / ".github" / "workflows"


class TestResolve(unittest.TestCase):
    def test_no_labels_is_an_app_on_no_stack(self):
        self.assertEqual(
            spawn_labels.resolve(["app-idea", "approved"]),
            {"stack": "", "kind": "app"},
        )

    def test_one_stack_label(self):
        self.assertEqual(
            spawn_labels.resolve(["app-idea", "approved", "nextjs"]),
            {"stack": "nextjs", "kind": "app"},
        )

    def test_two_stack_labels_fail(self):
        with self.assertRaises(spawn_labels.LabelError) as ctx:
            spawn_labels.resolve(["flutter", "nextjs"])
        self.assertIn("more than one stack label", str(ctx.exception))
        self.assertIn("flutter, nextjs", str(ctx.exception))

    def test_storage_label_makes_storage(self):
        self.assertEqual(
            spawn_labels.resolve(["app-idea", "approved", "storage"]),
            {"stack": "", "kind": "storage"},
        )

    def test_storage_with_a_stack_fails(self):
        for stack in spawn_labels.STACKS:
            with self.subTest(stack=stack):
                with self.assertRaises(spawn_labels.LabelError) as ctx:
                    spawn_labels.resolve(["storage", stack])
                self.assertIn("storage", str(ctx.exception))
                self.assertIn(stack, str(ctx.exception))

    def test_label_match_is_exact(self):
        # GitHub label names are what the workflow receives; a look-alike
        # such as `storage-ish` must not turn an app into a storage repo.
        self.assertEqual(spawn_labels.resolve(["storage-ish"])["kind"], "app")


class TestVisibility(unittest.TestCase):
    def test_storage_is_always_private(self):
        for given in ("public", "private", "", "PUBLIC"):
            with self.subTest(given=given):
                self.assertEqual(
                    spawn_labels.effective_visibility("storage", given), "private"
                )

    def test_app_keeps_public_and_private(self):
        self.assertEqual(spawn_labels.effective_visibility("app", "public"), "public")
        self.assertEqual(spawn_labels.effective_visibility("app", "private"), "private")

    def test_app_anything_else_is_private(self):
        self.assertEqual(spawn_labels.effective_visibility("app", "internal"), "private")


class TestCli(unittest.TestCase):
    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        env_backup = os.environ.pop("GITHUB_OUTPUT", None)
        try:
            with redirect_stdout(out), redirect_stderr(err):
                code = spawn_labels.main(argv)
        finally:
            if env_backup is not None:
                os.environ["GITHUB_OUTPUT"] = env_backup
        return code, out.getvalue(), err.getvalue()

    def test_labels_writes_kind_and_stack(self):
        code, out, _ = self.run_cli(["labels", "--labels-json", '["approved","storage"]'])
        self.assertEqual(code, 0)
        self.assertEqual(out, "stack=\nkind=storage\n")

    def test_labels_writes_to_github_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "out"
            os.environ["GITHUB_OUTPUT"] = str(target)
            try:
                out, err = io.StringIO(), io.StringIO()
                with redirect_stdout(out), redirect_stderr(err):
                    code = spawn_labels.main(["labels", "--labels-json", '["flutter"]'])
            finally:
                del os.environ["GITHUB_OUTPUT"]
            self.assertEqual(code, 0)
            self.assertEqual(target.read_text(), "stack=flutter\nkind=app\n")

    def test_labels_contradiction_exits_1_with_reason(self):
        code, out, err = self.run_cli(["labels", "--labels-json", '["storage","frappe"]'])
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("re-apply `approved`", err)

    def test_visibility_cli(self):
        code, out, _ = self.run_cli(["visibility", "--kind", "storage", "--visibility", "public"])
        self.assertEqual((code, out), (0, "private\n"))

    def test_visibility_cli_rejects_unknown_kind(self):
        code, _, err = self.run_cli(["visibility", "--kind", "library", "--visibility", "private"])
        self.assertEqual(code, 1)
        self.assertIn("Unknown kind", err)


class TestStorageTemplate(unittest.TestCase):
    """The real templates/storage/ tree seeds a README and nothing else."""

    TEMPLATE = REPO_ROOT / "templates" / "storage"

    def seed(self, dest):
        spec = Path(dest).parent / "spec.txt"
        spec.write_text("This is not an app to build.", encoding="utf-8")
        argv = [
            "seed_app_repo.py",
            "--template", str(self.TEMPLATE),
            "--dest", str(dest),
            "--name", "audit-logs",
            "--description", "Private storage repo for shipped audit logs.",
            "--spec-file", str(spec),
            "--owner", "RokctAI",
            "--visibility", "private",
            "--issue", "https://github.com/RokctAI/factory/issues/110",
        ]
        old = sys.argv
        sys.argv = argv
        try:
            with redirect_stdout(io.StringIO()):
                seed_app_repo.main()
        finally:
            sys.argv = old

    def test_is_flat(self):
        # Flat, so the seeder refuses a stack against it.
        self.assertFalse((self.TEMPLATE / "common").exists())

    def test_seeds_only_a_readme(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "seed"
            self.seed(dest)
            files = sorted(
                str(p.relative_to(dest)) for p in dest.rglob("*") if p.is_file()
            )
            self.assertEqual(files, ["README.md"])

    def test_readme_says_storage_and_names_the_repo(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "seed"
            self.seed(dest)
            body = (dest / "README.md").read_text(encoding="utf-8")
            self.assertTrue(body.startswith("# audit-logs\n"))
            self.assertIn("Private storage repo for shipped audit logs.", body)
            self.assertIn("storage repo, not an app", body)
            self.assertIn("no Build v0 issue", body)
            self.assertIn("https://github.com/RokctAI/factory/issues/110", body)
            self.assertNotIn("{{", body)
            # The brief is not copied: a storage repo has no spec to build from.
            self.assertNotIn("This is not an app to build.", body)

    def test_no_app_files(self):
        for name in ("AGENTS.md", "docs", ".rokct", "composer.json", ".relation"):
            with self.subTest(name=name):
                self.assertFalse((self.TEMPLATE / name).exists())


def step_blocks(path):
    """Map each `- name:` step of a workflow file to its text block.

    Plain text on purpose: the suite runs with no third-party packages
    (unit_tests.yml), so no YAML parser. Each block runs from its `- name:`
    line to the next step or job.
    """
    blocks, name, buf = {}, None, []
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("- name: ") or stripped.startswith("- uses: ") or (
            line.startswith("  ") and not line.startswith("    ") and stripped.endswith(":")
        ):
            if name:
                blocks[name] = "\n".join(buf)
            name = stripped[len("- name: "):] if stripped.startswith("- name: ") else None
            buf = [line]
        elif name:
            buf.append(line)
    if name:
        blocks[name] = "\n".join(buf)
    return blocks


class TestWorkflowWiring(unittest.TestCase):
    CREATE = WORKFLOWS / "app_create.yml"
    SPAWN = WORKFLOWS / "app_spawn.yml"

    def test_create_takes_kind_defaulting_to_app(self):
        text = self.CREATE.read_text(encoding="utf-8")
        self.assertIn(
            "      kind:\n        required: false\n        type: string\n"
            "        default: 'app'\n",
            text,
        )

    def test_build_v0_and_roadmap_skip_storage(self):
        steps = step_blocks(self.CREATE)
        for name in ("Open Build v0 issue", "Register with the roadmap"):
            with self.subTest(step=name):
                self.assertIn("if: inputs.kind != 'storage'", steps[name])

    def test_repo_is_created_with_the_resolved_visibility(self):
        steps = step_blocks(self.CREATE)
        self.assertIn(
            "VISIBILITY: ${{ steps.kind.outputs.visibility }}",
            steps["Create repository"],
        )
        self.assertNotIn("inputs.visibility", steps["Create repository"])
        self.assertIn("steps.kind.outputs.visibility", steps["Seed scaffold"])
        self.assertNotIn("inputs.visibility", steps["Seed scaffold"])
        self.assertIn("spawn_labels.py visibility", steps["Resolve kind and visibility"])
        names = list(steps)
        self.assertLess(
            names.index("Resolve kind and visibility"), names.index("Create repository")
        )

    def test_storage_seeds_from_storage_template(self):
        seed = step_blocks(self.CREATE)["Seed scaffold"]
        self.assertIn(
            "TEMPLATE: ${{ inputs.kind == 'storage' && 'templates/storage' || 'templates/app' }}",
            seed,
        )
        self.assertIn('--template "$TEMPLATE"', seed)

    def test_spawn_passes_kind_through(self):
        text = self.SPAWN.read_text(encoding="utf-8")
        self.assertIn("kind: ${{ steps.stack.outputs.kind }}", text)
        self.assertIn("kind: ${{ needs.parse.outputs.kind }}", text)
        steps = step_blocks(self.SPAWN)
        self.assertIn("spawn_labels.py labels", steps["Resolve stack and storage labels"])
        self.assertIn('[ "$KIND" = "storage" ]', steps["Comment and close"])


if __name__ == "__main__":
    unittest.main()
