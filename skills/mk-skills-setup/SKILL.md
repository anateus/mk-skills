---
name: mk-skills-setup
description: Install or refresh mk-skills' shared guidance in AGENTS.md or CLAUDE.md. Merges a managed block idempotently, previews by default, and backs up before applying.
---

# mk-skills Setup

Merge `assets/agents-guidance.md` into the host's persistent instructions. Only the marker-delimited managed block changes; surrounding content survives and repeated runs converge. Run the helper from this skill's directory.

## Run it

Preview the unified diff first:

```
scripts/merge-guidance.py --into agents-global
```

Apply once it looks right (saves a `<target>.bak` backup, then writes):

```
scripts/merge-guidance.py --into agents-global --apply
```

Target selection:

| flag | file |
|------|------|
| `--into agents-global` | `~/.agents/AGENTS.md` |
| `--into claude-global` | `~/.claude/CLAUDE.md` |
| `--into agents-project` | `./AGENTS.md` |
| `--into claude-project` | `./CLAUDE.md` |
| `--target PATH` | any explicit file |

Run with no target to list detected candidates and whether each already holds the managed block. A missing target file is only created with `--create`, and only when its parent directory already exists (it will not mkdir a surprising tree).

Keep local additions outside the managed markers; a later apply overwrites edits inside them. If the block already matches, the helper reports "up to date". Equivalent guidance elsewhere may make installation unnecessary, but the helper compares only its managed block.

## Exclude rules per target

By default, the full template is installed. To omit rules for one target, repeat `--exclude` with their IDs:

```
scripts/merge-guidance.py --into agents-global --exclude project-evidence --exclude sampling
```

This previews the change. Add `--apply` to write it and save the preference. Each invocation with `--exclude` replaces the target's entire exclusion list; order and duplicates don't matter. Without `--exclude`, later runs reuse that target's saved list. To restore the full template and remove the preference, use `--clear-exclusions` instead of `--exclude`. Both options require a target, and all rules can be excluded.

| ID | Rule omitted |
|----|--------------|
| `reframe` | Disambiguating requests |
| `project-evidence` | Verifying claims about a project |
| `sampling` | Reporting sampled or derived numbers |
| `verification` | Evidence for completion and search claims |
| `prose` | Writing and editing prose |
| `delegation` | Delegating work |
| `data-search` | Delegating searches or data extraction |
| `tracking` | Tracking and coordinating work |

The preference lives in one HTML comment just after the managed block's BEGIN marker, for example `<!-- mk-skills:exclude=project-evidence,sampling -->`. IDs are saved in template order. Other targets keep their own preferences and continue to receive the full template unless configured otherwise.

Unknown IDs, malformed preferences or an incomplete, duplicate or reversed marker pair stop the merge before any write. Older helpers don't honor exclusions. Update the helper before refreshing a filtered target.

## Extending what it ships

Edit `assets/agents-guidance.md` to change the guidance. When adding a rule or changing its trigger, update `RULES` in the helper and keep existing IDs stable. Re-run setup for each target. Keep only portable guidance here. Put task-specific details in the relevant skill.
