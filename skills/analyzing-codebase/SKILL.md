---
name: analyzing-codebase
description: Build an evidence-backed model of a codebase before consequential work. Use when entering an unfamiliar repository, inventorying contracts across languages or repositories, planning a codebase transition, discovering architecture, runtime boundaries, state, and test strategy, or explicitly auditing agent readiness. Supports for-contracts, for-transitioning, for-testing, and requested agent-readiness review. Do not use for a bounded lookup or routine edit in a familiar area.
---

# Analyzing Codebases

Learn enough of a system to make the next decision safely. Treat names such as `for-testing` as operating modes, not required invocation syntax: infer the mode from the task and activate this skill even when the user does not name one.

## Establish the model

1. Fix the analysis boundary: repository, subsystem, requested outcome, and available external references. Ask only when an unresolved choice would materially change the analysis.
2. Verify behavior from imports, entrypoints, call paths, configuration loading, persistence, and runtime wiring. Treat manifests, READMEs, design docs, issues, and comments as claims until code or runtime evidence supports them.
3. Survey before reading deeply. When the corpus or output is large, use `data-spelunking` to locate candidates, read narrow windows, and preserve the search boundary.
4. Record durable findings under `docs/code-analysis/` when the task needs them, unless the user selects another location. Preserve and extend current artifacts unless the user asks for a fresh pass.
5. Separate observed behavior, claimed intent, hypotheses, and open questions. Include file paths and symbols so another session can verify the model. Do not infer interfaces, routes, enums, or invariants from file or directory names; cite the symbol, and record "none found" when the code shows none. Check imports and manifests before attributing a schema or service to a local file.
6. If a proposal could bias discovery, ask bounded questions about current behavior. Preserve scope and safety constraints. Withhold the preferred solution when helpful, then compare options against the findings.

## Choose a mode

- For schemas, types, endpoints, external API clients, or boundaries across languages and repositories, read [for contracts](references/for-contracts.md). Its shared inventory feeds testing and transition analysis.
- For refactoring, modernization, language changes, or moving capabilities out of a monorepo, read [for transitioning](references/for-transitioning.md). Track callers, behavioral differences, cutover, and evidence required to retire the old path.
- For a testing-oriented analysis, including ordinary tests, property-based testing, stateful or generative testing, simulation, Hegel, or Antithesis, read [for testing](references/for-testing.md) and follow its conditional references.
- For an explicit fresh-agent startup and validation audit, read [agent readiness](references/agent-readiness.md). Skip it during routine orientation or small changes.
- For an explicit document/code [drift audit](references/drift-audit.md), bound the documents, claims and implementation paths. Don't expand it into a mandatory repository-wide audit.
- For architecture orientation without a testing deliverable, use the shared workflow above and the system-model portion of [system discovery](references/system-discovery.md).
- For a requested code graph, first define the question the graph must answer. Prefer built-in text and structural search for bounded questions. A future graph-indexing mode may add tools such as `sqry` or Graphify only after their availability, language coverage, generated-data location, and query value are verified.

## Finish proportionally

Do not turn every first contact with a repository into a full audit. Produce only the artifacts the current task needs, state what remains unexamined, and refresh provenance when the analyzed revision changes.
