# Visual overview

For a substantial plan or design explanation, put a compact map near the top so a reader can see the scope, connections and reason for the change before reading the details. Follow it with natural prose about decisions, tradeoffs and execution. Don't add a separate deliverable, generate HTML or open a browser for this.

## Choose the view

1. Identify the reader's main question and the boundaries the change crosses. Include unaffected neighbors when they explain an important dependency or risk.
2. Pick the smallest view that answers it. Combine views only when each adds information:
   - Schema or API diff for a contract change, including compatibility and affected consumers.
   - Data or control path for a request, event or dependency crossing components, with direction and handoffs.
   - State transitions for lifecycle changes, including failure and recovery paths where material.
   - Component or file tree for ownership and work boundaries, grounded in inspected paths.
3. Label current, proposed and unknown facts explicitly. Show owners, ordering, risks and handoffs where they matter. An unknown is not a proposed decision; name who must resolve it if known.
4. Cross-check the map against repository evidence, the detailed plan and acceptance criteria. Check arrow direction, before/after contracts, transitions, owners and dependencies. Mark unverified details as unknown instead of guessing. Update both map and prose when the design changes.

Use plain Markdown, lists, tables or a fenced text diagram that remains readable without a diagram renderer. Choose based on the information, not decoration. Keep small inline plans as prose or a short list when a map would add little.

## Example

A plan to add an optional request ID to an existing API might begin:

```text
CURRENT   client -> API -> worker       no request ID in the request
PROPOSED  client -> API -> worker       optional request ID passed through
UNKNOWN   worker owner: confirm whether downstream logs retain the ID
```

The optional field lets callers correlate a request without breaking existing clients. The API owner adds and forwards it; the worker owner confirms the logging handoff before any logging change is planned. Risk: older clients omit the field, so that path must keep working.

- Automated check, planned: exercise the API with and without the field and assert what the worker receives. Report execution and results separately from this plan.
- Human judgment, pending: worker owner decides whether downstream log retention is appropriate. Don't describe this decision as an executed check.

The example is illustrative, not evidence about a real system. In a real plan, replace its claims and owners with inspected facts and label unresolved details.
