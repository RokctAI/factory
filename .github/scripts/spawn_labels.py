#!/usr/bin/env python3
"""Read the labels on an approved `app-idea` issue into the spawn's choices.

Two choices ride on labels rather than form fields:

- **stack**: at most one of `flutter`, `nextjs`, `frappe` picks the template
  overlay. None means the stack-neutral common scaffold.
- **kind**: the `storage` label makes a bare storage repo instead of an app
  (Sticks queue item 106). A storage repo is always private, is seeded from
  `templates/storage/` (a README that says it is not an app), and gets no
  Build v0 issue and no roadmap hand-off, so no agent starts "building" in a
  repo that only holds files. A storage repo takes no stack label: there is
  no app to put on a stack.

Usage:
  spawn_labels.py labels --labels-json '["app-idea","approved","storage"]'
      Writes `stack=` and `kind=` to $GITHUB_OUTPUT (stdout when unset), or
      exits 1 with the reason on stderr.
  spawn_labels.py visibility --kind storage --visibility public
      Prints the visibility the repo is created with: always `private` for
      storage, otherwise the given value (anything but `public` is private).
"""
import argparse
import json
import os
import sys

STACKS = ("flutter", "nextjs", "frappe")
STORAGE_LABEL = "storage"
KINDS = ("app", "storage")


class LabelError(ValueError):
    """The labels contradict each other; the message says how to fix it."""


def resolve(labels):
    """Return {"stack": str, "kind": str} for a list of label names."""
    names = set(labels)
    stacks = sorted(names & set(STACKS))
    if len(stacks) > 1:
        raise LabelError(
            f"This issue carries more than one stack label ({', '.join(stacks)}) "
            "— the spawn cannot pick one. Remove all but one of "
            "`flutter`/`nextjs`/`frappe`, then re-apply `approved`."
        )
    kind = "storage" if STORAGE_LABEL in names else "app"
    if kind == "storage" and stacks:
        raise LabelError(
            f"This issue carries the `storage` label and the stack label "
            f"`{stacks[0]}`. A storage repo holds files only and has no app "
            "to put on a stack. Remove one of the two, then re-apply `approved`."
        )
    return {"stack": stacks[0] if stacks else "", "kind": kind}


def effective_visibility(kind, visibility):
    """The visibility a repo is created with. Storage is never public."""
    if kind == "storage":
        return "private"
    return "public" if visibility == "public" else "private"


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    lab = sub.add_parser("labels")
    lab.add_argument("--labels-json", required=True)
    vis = sub.add_parser("visibility")
    vis.add_argument("--kind", required=True)
    vis.add_argument("--visibility", default="private")
    args = ap.parse_args(argv)

    if args.cmd == "visibility":
        if args.kind not in KINDS:
            print(f"Unknown kind `{args.kind}`; expected one of {KINDS}.", file=sys.stderr)
            return 1
        print(effective_visibility(args.kind, args.visibility))
        return 0

    try:
        choice = resolve(json.loads(args.labels_json))
    except LabelError as err:
        print(str(err), file=sys.stderr)
        return 1
    lines = f"stack={choice['stack']}\nkind={choice['kind']}\n"
    target = os.environ.get("GITHUB_OUTPUT")
    if target:
        with open(target, "a", encoding="utf-8") as f:
            f.write(lines)
    else:
        sys.stdout.write(lines)
    print(f"Kind: {choice['kind']}; stack: {choice['stack'] or '(none)'}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
