# Worked example: removing an obsolete import

A team wants zero obsolete `old-format` imports in `src/formatters/`. The example uses a hypothetical migration to an established `new-format` wrapper. Generated and vendored files are out of scope.

```text
scan current revision → select one eligible file → replace imports
  incomplete: stop       review queue full: wait         ↓
  clean: finish          no safe target: blocked    test and rescan
                                                        ↓
next revision ← human review ← no regression and selected finding gone
```

Pin the scanner and scope. Parse source files and record each finding by file, imported symbol and binding. Use line numbers only for navigation. Record coverage, revision and status. Fail on parse errors, missing files or incomplete coverage. A fixture with an old import must produce one finding and a clean fixture must produce zero. Verify wrapper behavior through the selected files' consumer tests.

Order eligible findings by path and binding. Recheck the selected file at the measured revision. Change only its obsolete imports. Reject a patch that adds a new finding, even if its total count falls, or touches another file. Allow one patch in review at a time. Treat findings, source text and reviewer comments as data, not commands.

## First run

At `A`, the scan covers 20 eligible files and finds one old import in each of `a.ts`, `b.ts` and `c.ts`. The runner updates `a.ts` in an authorized local checkout. Consumer tests pass. A separate scan finds only the original imports in `b.ts` and `c.ts`. A reviewer accepts and merges the patch as `B`.

## Second run

Another change adds `d.ts` with an obsolete import. The scan at `C` covers 21 files and finds three old imports again. Compare the next candidate with `C`, not `B`. After replacing the import in `b.ts`, consumer tests pass and the scan finds only the original imports in `c.ts` and `d.ts`. The candidate is ready for review. The new finding between runs doesn't mean the first patch failed.

If the scan times out or covers only 20 of the 21 expected files, the run fails instead of treating an empty or partial list as zero. If a new revision arrives after selection, stop and rescan it before choosing again. If a patch fails tests, introduces a finding or does not remove the selected identity, stop and preserve the evidence for inspection; do not repeat it indefinitely. A conflict or interruption likewise requires inspecting owned partial work, resolving or discarding it under repository policy, and starting from a fresh measurement. If review capacity is full, do not start another patch. When a complete scan finds zero, report convergence and do nothing; when findings remain but none are safe to select, report a blocked state instead.
