---
name: planning-work
description: Plan executable slices from repository evidence. Use for implementation plans or work with multi-step dependencies, owned boundaries, and verification points.
---

# Planning Work

Build a route from current behavior to verified behavior. Link the originating specification when one exists. Inspect before naming exact paths, interfaces, or commands.

## Plan vertical slices

Prefer thin vertical slices that demonstrate observable behavior, leave the workspace coherent and reduce uncertainty.

Specify the next executable slice precisely. For later slices, record outcomes and dependencies, adding exact edits when their interfaces are known:

- the outcome and acceptance criterion it advances;
- owned files or components, based on repository evidence;
- dependencies and ordering constraints;
- expected outputs, including behavior and durable artifacts;
- verification that demonstrates the outcome with a specific command or inspection.

Prove contracts before dependent work. If one team writes events and another consumes them, send one event through the real entry point and verify the downstream effect before expanding either side. Keep tests with each slice. Note shared files, coordination, migrations, rollout and rollback where relevant.

Use a small reversible probe for empirical feasibility questions. For broad compatibility changes, consider expand, migrate, then contract stages so consumers can move without a flag day.

When a consequential change establishes new module, type, or ownership boundaries, sketch the caller's real usage before settling those boundaries. Compare at least two genuinely different shapes and their invariants against existing entrypoints and consumers, then choose a shape whose interface keeps policy with its owner. This is a conditional design aid, not a ritual for every plan. Read [architecture sketch](references/architecture-sketch.md) when these boundaries are uncertain.

For plans spanning components, owners or rollout stages, read [visual overview](references/visual-overview.md) before drafting, even for a short plan. Show the current and proposed paths up top. Explain tradeoffs below and separate planned checks from pending human judgment. Keep simple plans brief.

## Executable topology

Plans can stay inline. Give each slice executable inputs, outputs and checks. Delegate independent slices with distinct owners when authorized and worthwhile. Verify peer results directly.
When the request asks for a reusable pipeline, coordination across workstreams, or possible agent delegation, you MUST read the [pipeline catalog](references/pipeline-catalog.md) before recommending a sequence or dispatch. Select only applicable steps; catalog entries do not make stages mandatory.

Tracker publication, commits, branches, and worktrees belong to repository or user policy, not the core plan format.

When sequencing, dependency, rollout, or rollback assumptions are materially uncertain, use `adversarial-refinement` on the draft plan.

## Plan artifacts are shipped artifacts

Treat code blocks, queries and commands as executable. Check interpolation and correlation scope. After design changes, rederive numbers and update the snippets themselves, not just the prose.

## Final check

Confirm that dependencies form a valid order, every acceptance criterion has coverage, every slice traces to a requirement or the stated intent, early slices deliver something observable rather than only scaffolding, risky assumptions are surfaced early, and completion claims map to fresh evidence. For consequential plans, check likely omitted user inputs and boundary failures, tying material cases to the slices that own them without inventing requirements.
