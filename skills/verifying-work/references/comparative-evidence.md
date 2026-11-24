# Verifying comparative claims

Use this when a claim about improvement, regression, or equivalence will change a decision. First name the outcome that matters and the change big enough to matter. A higher aggregate score is not the same claim as better detection, fewer false alarms, or less work.

## Make the comparison credible

Pin the baseline and candidate. Use the same inputs, commands, environment, and warmup. Compare outcomes on the same cases and declare the rubric and decision rule before reading the held-out results. Keep anything learned while building or tuning the candidate out of the held-out set.

Check that both arms had a chance to work. Record which guidance was opened and which checks ran when those facts affect interpretation. A read or tool call does not prove the guidance was used well. A synthetic case establishes only the behavior it represents. If both arms pass everything, the sample did not distinguish them.

## Keep separate counts

- **Outcome:** Did the run find the known defect, preserve the contract, or satisfy the user-visible requirement? Verify it at the consumer boundary. A reassuring report or a blocking decision for an unrelated reason does not prove detection.
- **Decision:** Did it allow an unsafe case through or block a control? A control has no known defect, not necessarily no defect. Check novel blockers against the evidence before calling them false alarms. A defect that slips through in any repeat is still an observed escape.
- **Completeness and effort:** Count failures, timeouts, missing reports, and missing coverage separately. They are not clean outcomes. Compare effort on the same cases, and show small local changes separately from small changes that alter a contract.

Report case pairs that improved, worsened, tied, or were incomplete. Repeated runs show how often a case changes outcome; they do not add independent cases. A repeatable change on a few cases is worth reporting even if the overall result is uncertain. Conversely, a small sample with no observed failures is not a safety guarantee.

## Calibrate the conclusion

Separate what happened in the sample from what is likely elsewhere. Name the confounders or missing evidence that could change the decision. Use `reasoning-under-uncertainty` when available and useful. Start with counts, bounds, or sensitivity before adding a model. Do not invent a prior, assume the sampled cases represent production, or add precision that would not change the next step.
