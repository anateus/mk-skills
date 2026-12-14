#!/usr/bin/env python3
"""Merge mk-skills' shipped agent guidance into a host AGENTS.md / CLAUDE.md.

The managed block stores the target's exclusions alongside the selected
rules from ../assets/agents-guidance.md. Refreshes preserve local overrides
outside the block and reuse the selection unless explicitly changed.

Safety: dry-run by default (prints a unified diff); --apply writes and first
saves a <target>.bak backup. Never creates files in surprising places — the
target's parent directory must already exist, and a brand-new target file is
only created with --create.

Usage:
  merge-guidance.py --into agents-global            # dry-run (default)
  merge-guidance.py --into agents-global --apply
  merge-guidance.py --into agents-global --exclude prose --exclude sampling
  merge-guidance.py --into agents-global --clear-exclusions
  merge-guidance.py --target /path/to/AGENTS.md --apply
  merge-guidance.py                                 # list detected targets

  --into  agents-global  -> ~/.agents/AGENTS.md
          claude-global  -> ~/.claude/CLAUDE.md
          agents-project -> ./AGENTS.md
          claude-project -> ./CLAUDE.md
"""
from __future__ import annotations

import argparse
import difflib
import re
import shutil
import sys
from pathlib import Path

BEGIN = "<!-- BEGIN mk-skills:agent-guidance (managed block — edits between the markers are overwritten on re-run) -->"
END = "<!-- END mk-skills:agent-guidance -->"
EXCLUDE = "<!-- mk-skills:exclude="

# Stable CLI names, independent of paragraph order or edits to the rule bodies.
RULES = {
    "reframe": "a request could describe materially different problems",
    "project-evidence": "you are about to state or rely on how a project works",
    "sampling": "you are about to report a sampled or derived number",
    "verification": "you are about to claim work is verified, passing, complete, or a search found nothing",
    "prose": "you are writing or editing a prose deliverable",
    "delegation": "you are about to delegate work",
    "data-search": "you are dispatching an agent to search or extract from files, logs, transcripts, datasets, or trackers",
    "tracking": "you are choosing how to track or coordinate work",
}

TARGETS = {
    "agents-global": Path.home() / ".agents" / "AGENTS.md",
    "claude-global": Path.home() / ".claude" / "CLAUDE.md",
    "agents-project": Path.cwd() / "AGENTS.md",
    "claude-project": Path.cwd() / "CLAUDE.md",
}


def fragment_path() -> Path:
    return Path(__file__).resolve().parent.parent / "assets" / "agents-guidance.md"


def build_block(excluded: set[str]) -> str:
    fragment = fragment_path().read_text(encoding="utf-8").strip()
    if not excluded:
        return f"{BEGIN}\n{fragment}\n{END}"

    names = {condition: name for name, condition in RULES.items()}
    sections = {}
    for section in re.split(r"\n\n(?=<important )", fragment):
        match = re.fullmatch(r'<important if="([^"]+)">\n.*\n</important>', section, re.DOTALL)
        name = names.get(match[1]) if match else None
        if not name or name in sections or section.count("</important>") != 1:
            raise ValueError("unrecognized or duplicate rule in agents-guidance.md")
        sections[name] = section
    if sections.keys() != RULES.keys():
        raise ValueError("missing rule in agents-guidance.md; check the setup rule names")
    selection = ",".join(name for name in sections if name in excluded)
    body = "\n\n".join(text for name, text in sections.items() if name not in excluded)
    return "\n".join(part for part in (BEGIN, f"{EXCLUDE}{selection} -->", body, END) if part)


def saved_exclusions(body: str) -> set[str]:
    lines = [line for line in body.splitlines() if "mk-skills:exclude" in line]
    if not lines:
        return set()
    if len(lines) != 1 or not lines[0].startswith(EXCLUDE) or not lines[0].endswith(" -->"):
        raise ValueError("malformed or duplicate mk-skills:exclude comment")
    names = lines[0][len(EXCLUDE):-4].split(",")
    unknown = set(names) - RULES.keys()
    if unknown or len(names) != len(set(names)):
        raise ValueError(f"invalid saved exclusions: {names!r}")
    return set(names)


def merged_text(existing: str, requested: list[str] | None) -> str:
    newline = "\r\n" if "\r\n" in existing else "\n"
    markers = list(re.finditer(r"(?m)^[ \t]*<!-- (?:BEGIN|END) mk-skills:agent-guidance[^\r\n]*", existing))
    if markers:
        if [m[0] for m in markers] != [BEGIN, END]:
            raise ValueError("expected one complete, ordered pair of managed guidance markers")
        start, end = markers
        saved = saved_exclusions(existing[start.end():end.start()])
        block = build_block(saved if requested is None else set(requested))
        return existing[:start.start()] + block.replace("\n", newline) + existing[end.end():]

    block = build_block(set(requested or ())).replace("\n", newline) + newline
    if not existing:
        return block
    separator = "" if existing.endswith(newline * 2) else newline if existing.endswith(newline) else newline * 2
    return existing + separator + block


def list_targets() -> None:
    print("Detected candidate targets (pass one via --into or --target):\n")
    for key, path in TARGETS.items():
        state = "exists" if path.is_file() else ("parent ok" if path.parent.is_dir() else "no parent dir")
        managed = ""
        if path.is_file() and BEGIN in path.read_text(errors="replace"):
            managed = "  [already has managed block]"
        print(f"  --into {key:<15} {path}   ({state}){managed}")
    print("\nDry-run by default; add --apply to write (a .bak backup is saved first).")


def main() -> int:
    ap = argparse.ArgumentParser(description="Merge mk-skills agent guidance into AGENTS.md/CLAUDE.md.")
    targets = ap.add_mutually_exclusive_group()
    targets.add_argument("--into", choices=sorted(TARGETS), help="a standard target location")
    targets.add_argument("--target", help="explicit path to the file to merge into")
    selection = ap.add_mutually_exclusive_group()
    selection.add_argument("--exclude", action="append", choices=RULES,
                           help="replace this target's saved exclusions; repeat for each rule")
    selection.add_argument("--clear-exclusions", action="store_true",
                           help="restore all shared rules for this target")
    ap.add_argument("--apply", action="store_true", help="write changes (default: dry-run diff)")
    ap.add_argument("--create", action="store_true", help="allow creating the target file if absent")
    args = ap.parse_args()

    if not args.into and not args.target:
        if args.exclude or args.clear_exclusions:
            ap.error("select a target with --into or --target to change exclusions")
        list_targets()
        return 0

    target = Path(args.target).expanduser() if args.target else TARGETS[args.into]

    if target.is_file():
        try:
            existing = target.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            ap.error(f"{target} is not valid UTF-8; refusing to overwrite it")
    elif target.exists():
        print(f"error: {target} exists but is not a regular file", file=sys.stderr)
        return 2
    else:
        if not args.create:
            print(f"error: {target} does not exist. Pass --create to make it.", file=sys.stderr)
            return 2
        if not target.parent.is_dir():
            print(f"error: parent dir {target.parent} does not exist (refusing to mkdir).", file=sys.stderr)
            return 2
        existing = ""

    try:
        new_text = merged_text(existing, [] if args.clear_exclusions else args.exclude)
    except ValueError as error:
        ap.error(str(error))

    if new_text == existing:
        print(f"up to date: {target} already contains the current guidance block. No change.")
        return 0

    diff = "".join(
        difflib.unified_diff(
            existing.splitlines(keepends=True),
            new_text.splitlines(keepends=True),
            fromfile=str(target),
            tofile=f"{target} (after merge)",
        )
    )
    action = "UPDATE" if (BEGIN in existing) else ("CREATE" if existing == "" else "APPEND")
    print(f"[{action}] {target}\n")
    print(diff or "(no textual diff)")

    if not args.apply:
        print("\nDry-run only. Re-run with --apply to write (a .bak backup is saved first).")
        return 0

    if target.is_file():
        backup = target.with_suffix(target.suffix + ".bak")
        shutil.copy2(target, backup)
        print(f"\nbackup: {backup}")
    target.write_bytes(new_text.encode("utf-8"))
    print(f"wrote: {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
