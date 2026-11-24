---
name: verifying-work
description: Verify changes and calibrate conclusions against direct evidence. Use before reporting that work is fixed, passing, complete, or ready, or that an experiment showed an improvement, regression, or no difference, even if no one explicitly asks for verification.
---

# Verifying Work

Map each completion claim to fresh, relevant evidence before stating it as fact.

## Verification gate

1. List the claims the handoff or response will make.
2. Choose evidence that directly proves each claim: the focused behavior test for a fix, the affected suite for regressions, a build for buildability, or inspection for an artifact property.
3. Run the command or inspection and read its full result, exit status, failures, warnings, and scope. Reuse your directly inspected evidence from this work when relevant code, inputs, configuration, and environment are unchanged, unless current instructions require a new run.
4. Compare the observed result with the claim. A peer report, stale output, nearby check, or confidence cannot substitute for your direct check.
5. State only what the evidence supports, including relevant limitations and unverified areas.

Scale breadth to impact, but never scale away the direct check. If verification cannot run, report the blocker and narrow the claim instead of predicting success.

Evidence expires when code, inputs, configuration, or environment relevant to the claim changes. Re-run the affected check after such changes.

For a changed CLI, run its non-TTY entrypoint: missing-input errors and exit codes, layered help/examples, composable output, and dry-run and retry behavior where relevant. Specifications and unit-only checks cannot establish the executable contract.

For claims of improvement, regression, or no difference, read [comparative evidence](references/comparative-evidence.md). Pair outcomes by case; repeats are not independent cases. Separate detection, decisions, failures, and effort.

Do not let a handoff strengthen the evidence. Check the actual consumer: a successful check is not proof that branch protection permits a merge, and a block for an unrelated reason is not proof the defect was found. Report missing evidence separately from a failed check or a clean result.

For PR checks, read [PR check triage](../diagnosing-bugs/references/pr-check-triage.md).

## Regression protection

When claiming regression protection, trace the check from its source and generated artifacts through the documented command, test discovery, and CI selection. Run the real entrypoint from committed inputs. A directly executed test doesn't establish that the normal workflow selects it. Required checks should fail visibly when their script, bundle, or prerequisites are missing.

For configuration changes, exercise the committed configuration or its rendered output against the consumer contract. A synthetic fixture establishes only the behavior represented by that fixture. Check relevant environment inputs and workflow path filters so production configuration can't change outside the claimed coverage.

## Sweep integrity

A check that cannot fail is not evidence. Before claiming a custom search found nothing, prove detection with a disposable positive fixture exercising the same search boundary. Never plant data in the real corpus. Check errors and enumerate all occurrences. Run an available end-to-end check instead of deferring it to a manual step.

For requests to build reusable verification capability, use `building-verification-harnesses` for construction and maintenance. Routine verification stays here.
