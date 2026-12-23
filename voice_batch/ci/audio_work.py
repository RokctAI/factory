#!/usr/bin/env python3
"""Unfinished lesson takes, kept between Lesson audio runs, one file per lesson part.

    GH_TOKEN=... audio_work.py restore --lessons-root _lessons --persona tutor_001 --lessons <rel>,<rel> --work DIR
    GH_TOKEN=... audio_work.py save    --lessons-root _lessons --persona tutor_001 --lessons <rel>,<rel> --work DIR

A line takes hours on a CPU, so a run often stops at its time budget with
takes made and the line not done; the next run carries on from them
(run.py render_rounds). They live as assets on a private lessons
pre-release (audio-work), never in this public repo's cache.

One asset per lesson part, work-<persona>-<hash of the lesson path>.tar.gz.
It used to be one per persona, but a run has up to three jobs for the same
persona: each saved its own work over the others', and two jobs in three
lost their takes and started those lines again (found 2026-12-23).

restore: this job's lessons only. A part with no asset of its own takes its
folder from the old per-persona asset if that is still there.
save: uploads a part that has takes left, removes the asset of a part that
has none. It touches this job's own assets and no others.

Logs carry personas and counts only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import lesson_lines as L  # noqa: E402

REPO = os.environ.get("LESSONS_REPO", "RokctAI/lessons")
TAG = "audio-work"


def asset_name(persona: str, rel: str) -> str:
    return f"work-{persona}-{hashlib.sha256(rel.encode()).hexdigest()[:16]}.tar.gz"


def legacy_name(persona: str) -> str:
    return f"work-{persona}.tar.gz"


def gh(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["gh", *args], check=False, capture_output=True, text=True)


def retry(*args: str, tries: int = 4) -> bool:
    for n in range(tries):
        if gh(*args).returncode == 0:
            return True
        if n + 1 < tries:
            time.sleep(2 ** (n + 1))
    return False


def assets() -> set[str] | None:
    """Names on the pre-release; None when it does not exist (or can't be read)."""
    r = gh("release", "view", TAG, "--repo", REPO, "--json", "assets")
    return {a["name"] for a in json.loads(r.stdout).get("assets", [])} if r.returncode == 0 else None


def parts(lessons_root: Path, persona: str, rels: list[str]) -> list[tuple[str, str]]:
    """[(lesson rel, its folder under --work)], as lesson_audio.render_lesson lays them out."""
    out = []
    for rel in rels:
        try:
            r = L.roles(lessons_root, L.curriculum_root(lessons_root) / rel)
        except (L.LessonError, OSError, ValueError) as exc:
            print(f"::warning::{rel}: its takes can't be kept, {type(exc).__name__}: {str(exc)[:120]}")
            continue
        out.append((rel, f"{r['lesson_id']}/{persona}"))
    return out


def unpack(tar: Path, work: Path, only: set[str]) -> set[str]:
    """Extract the files under the folders in `only`; returns the folders found."""
    found = set()
    with tarfile.open(tar) as t:
        for m in t:
            p = PurePosixPath(m.name)
            top = "/".join(p.parts[:2])
            if m.isfile() and ".." not in p.parts and top in only:
                t.extract(m, work, filter="data")
                found.add(top)
    return found


def has_files(d: Path) -> bool:
    return d.is_dir() and any(p.is_file() for p in d.rglob("*"))


def restore(todo: list[tuple[str, str]], persona: str, work: Path) -> int:
    work.mkdir(parents=True, exist_ok=True)
    names = assets()
    if names is None:
        print("::warning::no audio-work pre-release to read: every line starts from its first take")
        names = set()
    got: set[str] = set()
    with tempfile.TemporaryDirectory() as tmp:
        def fetch(name: str) -> Path | None:
            ok = retry("release", "download", TAG, "--repo", REPO, "--pattern", name, "--dir", tmp, "--clobber")
            return Path(tmp) / name if ok else None

        for rel, folder in todo:
            if asset_name(persona, rel) in names:
                f = fetch(asset_name(persona, rel))
                if f:
                    got |= unpack(f, work, {folder})
                    f.unlink()
        rest = {folder for _rel, folder in todo} - got
        if rest and legacy_name(persona) in names:
            f = fetch(legacy_name(persona))
            if f:
                got |= unpack(f, work, rest)
    print(f"{persona}: unfinished takes restored for {len(got)} of {len(todo)} lesson part(s)")
    return 0


def save(todo: list[tuple[str, str]], persona: str, work: Path) -> int:
    names = assets()
    if names is None:
        gh("release", "create", TAG, "--repo", REPO, "--prerelease", "--target", "main",
           "--title", "Lesson audio: unfinished takes", "--notes", "Work state for runs that hit the time budget.")
        names = assets()
        if names is None:
            print("::error::the audio-work pre-release can't be read or made")
            return 1
    kept, failed = 0, 0
    with tempfile.TemporaryDirectory() as tmp:
        for rel, folder in todo:
            name = asset_name(persona, rel)
            if has_files(work / folder):
                f = Path(tmp) / name
                with tarfile.open(f, "w:gz") as t:
                    t.add(work / folder, arcname=folder)
                if retry("release", "upload", TAG, str(f), "--repo", REPO, "--clobber"):
                    kept += 1
                else:
                    failed += 1
                f.unlink()
            elif name in names:
                gh("release", "delete-asset", TAG, name, "--repo", REPO, "--yes")
    print(f"{persona}: unfinished takes kept for {kept} lesson part(s)")
    if failed:
        print(f"::error::{failed} lesson part(s) of {persona} could not be saved")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("restore", "save"))
    ap.add_argument("--lessons-root", required=True)
    ap.add_argument("--persona", required=True)
    ap.add_argument("--lessons", required=True)
    ap.add_argument("--work", required=True)
    args = ap.parse_args(argv)
    rels = [x for x in args.lessons.split(",") if x]
    todo = parts(Path(args.lessons_root).resolve(), args.persona, rels)
    return {"restore": restore, "save": save}[args.cmd](todo, args.persona, Path(args.work).resolve())


if __name__ == "__main__":
    sys.exit(main())
