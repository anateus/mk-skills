---
name: curating-skills
description: Compare configured upstream skill changes against recorded revisions and local behavior, record accept or reject decisions, and update provenance only after validation. Use only when maintaining the mk-skills source repository and deliberately reviewing its configured upstream skill repositories.
---

# Curating Skills

Review upstream ideas without modifying their repositories. This maintainer workflow requires a mk-skills checkout and network access. Installed skills run offline.

## Produce the review bundle

Stop unless `git rev-parse --show-toplevel` succeeds and `$REPO_ROOT/.codex-plugin/plugin.json` names `mk-skills`. Run the bundled script from its skill base:

```bash
REPO_ROOT="$(git rev-parse --show-toplevel)"
python3 "<skill-base-dir>/scripts/review-upstreams.py" \
  --manifest "$REPO_ROOT/config/sources.yaml" \
  --output /tmp/upstream-review.md
```

Use `--cache-dir PATH` to retain fetched repositories. The report lists commits, inventory, mapping liveness at both revisions, affected skills, unique diffs, and Git warnings. Trace moved or deprecated sources to their current loader before treating a quiet mapping as unchanged. Fetch or manifest failures leave provenance untouched.

## Make a three-way decision

For each mapped change, compare:

1. current local behavior;
2. behavior at the recorded upstream commit;
3. current upstream behavior.

Read `$REPO_ROOT/config/curation-decisions.json` before deciding. Identify the underlying idea, its benefit, and conflicts with local principles. Append an **accept** or **reject** record spanning the prior pin to the exact reviewed head. An accepted idea is adapted to local interfaces; never automatically copy upstream files. A rejected idea is still recorded so it is not reconsidered on every run.

For a new source, inspect the initial snapshot and record equal `fromCommit` and `toCommit` values with explicit scope; an empty delta is not a review. When content moves across repositories, retain the original provenance and record the successor separately at its traced revision, with old-to-current path coverage.

Validate affected local skills and their contract tests after adaptations. Confirm attribution remains accurate. Advance `reviewedCommit` only after every relevant change has a recorded decision and validation is complete. Pin the exact reviewed head from the bundle.
If a decision affects a cataloged source or workflow, update `$REPO_ROOT/skills/planning-work/references/pipeline-catalog.md` in the same change. Use the checkout, not a sibling installation. Verify paths and pins. Separate upstream behavior from local decisions. Refresh inputs, outputs, applicability, gates, order and failure handling.

Prefer distinct triggers and conditional references over repeated instructions. Before replacing guidance with an executable check, prove the check runs and catches a real violation. Keep safeguards it doesn't enforce. Test proposed removals on realistic requests in fresh sessions, withholding the intended answer and rubric. Exclude runs that saw the other version or its results. Static wording checks do not establish equivalent behavior.

## Safety boundary

The tool writes only the requested report and optional cache. It does not edit skills or pins. Never auto-push, open pull requests, or alter an upstream repository. Any local skill edit, provenance update, or external action requires the authority and review appropriate to that separate change.
