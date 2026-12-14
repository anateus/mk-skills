---
name: clarifying-work
description: Resolve consequential uncertainty from evidence. Use for ambiguous or integration-heavy work, tracker tickets with material unresolved choices, or requests to reframe a problem or find useful domain terms and analogies.
---

# Clarifying Work

Reduce consequential uncertainty before choosing a solution. Scale the effort to rework risk: a clear local edit may need no questions, while a cross-system change may need an integration map.

## Clarify from evidence

1. Inspect the repository, documentation, configuration, and established conversation to discover facts locally.
2. Separate known facts, reasonable inferences, and unresolved choices.
3. Rank uncertainties by how much a wrong assumption would change scope, architecture, safety, or acceptance.
4. Use a stated reversible assumption for low-risk gaps. Ask only about material choices evidence cannot resolve, naming the concrete options with their trade-offs and a recommended default. Group independent questions; wait for prerequisites before asking dependent ones.

Do not turn clarification into a generic interview or ask for facts available in the workspace.

If different interpretations would change the work, name them and check what distinguishes them. For “the export is slow,” compare time to first output with throughput afterward. Skip distinctions that don't affect the decision.

When a proposal could bias discovery, investigate current behavior first. Give researchers the scope and constraints, including safety requirements, without suggesting a preferred answer. Bring evidence and unresolved questions back to the design decision.

When the user asks to reframe a problem, or missing domain terms or analogies could change a consequential decision, use [reframing](references/reframing.md). Skip this discovery for ordinary edits where the problem and decision are already clear.

For empirical uncertainty, run the smallest reversible feasibility probe within the task's authority. Label temporary artifacts and report what the probe establishes. A feasibility question does not authorize shipping a prototype.

## Integration scan

Check only the dimensions relevant to the request:

- integration consumers and downstream callers;
- failure modes, recovery, and partial success;
- schema propagation, compatibility, and migrations;
- lifecycle, ownership, cleanup, and concurrency;
- authorization, trust boundaries, and sensitive data;
- dependency scope, versioning, and availability;
- configuration, defaults, overrides, and environments;
- edge cases, limits, and unsupported states.

For changes spanning boundaries, produce a compact integration map: affected producers and consumers, contracts that change, state or control flow between them, and open risks. The map is an aid when warranted, not a required artifact.

For a cross-boundary change, establish the effective configuration after defaults and overrides, the resource owner, supported input variants, and prerequisites already available in each environment. Check the current consumer path rather than assuming the path from an older plan still applies. During ownership transfers or staged rollout, identify which component owns the resource at each step and whether intermediate states work.

## Outcome

Report what the evidence settled and any decision still needed. Preserve the user's scope.

When the request is understood but a proposed direction remains insufficiently challenged, use `adversarial-refinement`; do not keep inventing clarification questions.
