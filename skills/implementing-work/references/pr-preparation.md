# Preparing an authored PR for review

Use this mode when asked to prepare a PR, tidy this PR, clean up commits, annotate the diff, or make an authored change easier to review. Keep reviewer-side evaluation and finding capture in `reviewing-code`. Drafting review guidance does not establish that the change is correct.

1. Identify the exact target from a supplied PR or the current branch, checking its base, head, working tree, commits, changed paths, diff, existing description, and linked issue. Do not assume the branch points to the intended PR. Separate generated or mechanical changes from behavioral logic and note unrelated changes.
2. Check the description against the actual diff and fresh evidence. Draft the [reviewer overview](#reviewer-overview) first. Link the real tracker issue when known and say what it delivers. Explain internal phase references through their source. Don't invent a ticket or present an unverified check as passing.
3. If the diff remains hard to review, propose a coherent split rather than masking it with notes. Distinguish unfinished work, which warrants a draft PR, from completed work with an external merge gate, which should remain a regular PR with the precise gate and clearing condition noted. Keep later release prerequisites separate from merge gates.
4. For specifically authorized history cleanup, agree on the target commits and intended groupings before rewriting. Record the original head, tree, base, and working-tree state first. Preserve unrelated and uncommitted work. Afterward compare the complete resulting tree with the recorded original, not just the diffstat or apparent size, and inspect any intended differences. Stop if content changed unexpectedly. Never treat a matching diffstat as content identity.

Preparing a draft description or cleanup proposal does not authorize posting, pushing, force-pushing, rebasing, merging, or changing PR state. Obtain separate authorization for those actions, follow repository policy, and do not bypass hooks. Report what was drafted, what was verified, and what still needs approval.

## Reviewer overview

Give the reviewer a first screen they can use before opening the diff. Lead with what changes for whom and why. For a substantial PR, show the affected system in one compact view. Include the boundary where behavior changes, important paths that stay the same, and any failure path or rollout gate that changes the decision to merge.

Use a small contract diff for an API change, a before/after table for behavior across cases, or a labeled flow for ordering and ownership. If most of the structure is new, show the resulting shape. Use real names from the patch and a format the destination renders. Keep required repository sections. A sentence can cover a trivial change.

For example, a change to retry handling might open like this:

> A retry after a lost acknowledgment no longer queues a second export. Review the uniqueness constraint and the enqueue transaction together.
>
> ```text
> POST /exports → claim (account, request ID)
>                  ├─ new    → queue export and commit → return new ID
>                  └─ repeat → read original export    → return original ID
> ```
>
> Merge gate: merging deploys the writer, so wait until the unique index is ready.

Below the overview, use the author's natural voice to explain decisions, tradeoffs, evidence, gaps and rollout order that the view can't show. Point to the code worth inspecting first. Don't narrate the diagram again or turn the file list into a changelog. These conventions are for PR descriptions, not inline review comments.
