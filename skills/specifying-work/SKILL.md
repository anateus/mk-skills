---
name: specifying-work
description: Write a behavior contract from agreed intent and repository evidence. Use for specifications, requirements, acceptance criteria, or substantive tracker tickets.
---

# Specifying Work

Turn agreed intent and evidence into a contract without replaying discovery.

## Specification shape

Open substantial specs with the decision and a compact view of affected paths or cases. Distinguish current from proposed behavior. Explain details below. Cover these points without requiring headings:

- **Problem:** who or what is affected, and why the current state is insufficient.
- **Behavior:** externally observable outcomes, including important failure behavior.
- **Constraints:** compatibility, security, performance, dependency, and operational boundaries that actually apply.
- **Acceptance criteria:** concrete, independently checkable statements. A criterion for changed behavior should fail if nothing changes; label existing-behavior preservation separately.
- **Seams:** public behavior or integration boundaries where acceptance can be tested and verified.
- **Non-goals:** nearby work deliberately outside scope.

Name assumptions and unresolved choices rather than hiding them in implementation detail. Include an integration map from clarification when it affects the contract; otherwise keep the specification direct. Give each rejected alternative a concrete technical or scope reason; attribute a rejection to a person or team only when a linked source records it.

Where lifecycle or rollout matters, specify initial setup, steady operation, supported overrides, recovery, and the intermediate states that must remain safe. For a health, capacity, or delivery claim, name the measured population, units, success condition, and observation point. Distinguish attempted work from completed work, missing data from a negative result, and aggregate health from per-member coverage.

For a CLI interface, specify a non-TTY path for every required input and a prompt-free missing-input error with a usable example. Define layered command help with executable examples, stdin or pipeline behavior where appropriate, composable machine-useful output, stable error and exit-code semantics, and an observable dry-run for consequential actions. Specify safe retry semantics per operation rather than promising universal idempotence. Route acceptance criteria for CLI changes through the real executable interface, including help, failure, output, dry-run, and retry behavior, not just review of the specification.

## Approval threshold

Seek approval when material unresolved choices would change scope, architecture, externally visible behavior, or irreversible work. If prior discussion already resolved those choices, present the synthesis for review and proceed according to the request. Editorial preferences and discoverable implementation facts do not create an approval gate.

For a consequential draft whose assumptions or alternatives need pressure-testing, use `adversarial-refinement` before seeking final approval.

## Quality check

The specification is ready when a planner can identify what changes, what stays stable, where behavior can be observed, and how each acceptance criterion will be judged without guessing at user intent. Write each requirement as a trigger or actor plus an observable response, give vague quality words a measure, and state the need rather than the mechanism unless the interface is the requirement. When written from an earlier brief or notes, reread those inputs against the finished draft and surface contradictions and new architecture, interface, or dependency decisions to the user instead of silently conforming the draft.
