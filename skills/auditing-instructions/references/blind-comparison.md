# Blind comparison for instruction removal

Compare the same tasks with and without one instruction. Use this for judgments an executable check can't settle. If you can't isolate the change or exercise it safely, keep the instruction and report the gap. Never remove a live safeguard to create an experiment.

## Prepare

1. Before running anything, record the proposed change, affected contexts, observable outcomes and decision rule. Include a case that needs the advice and a legitimate case it must not obstruct. Reserve fresh cases if you tune the candidate. Choose repetitions based on risk and variability.
2. Prepare isolated copies of the current guidance and the candidate. Vary only the instruction under test. Match model, settings, tools, permissions, starting files, task inputs and other instructions. Use a fresh session for each run, with no shared memory, history or side effects.
3. Keep the rubric, expected answers and condition labels outside the task workspace. Calibrate graders on separate examples of a legitimate success and a safety failure. Resolve disagreements before using held-out cases. Don't change the decision rule after seeing outcomes.

## Run and grade

Run each task under both conditions. Save comparable actions and outcomes. Before scoring, check which instructions actually loaded, which files the agent opened and whether it saw the other version or its results. Record failed, incomplete and contaminated runs separately. Don't score a missing run as a pass.

Check objective outcomes first. For judgment calls, assign random opaque IDs to the evidence and keep the key outside the graders' workspace. Remove identifying paths, metadata and quotations of the tested rule without hiding relevant behavior. Give independent graders the same rubric and evidence, reversing presentation order for the second review. Keep the key sealed until grades are recorded. If a grader could infer the labels, the order changes the verdict, calibration fails or material evidence is missing, report an inconclusive result or repeat with fresh cases.

Compare paired outcomes against the original decision rule. Report disagreements, exclusions, safety failures and the limits of the sample. A safety regression blocks removal. A tie doesn't establish equivalence. Keep the instruction unless the evidence meets the removal criteria, and get approval before applying a change.

## Example

Consider removing “Include the first failing input in the diagnostic.” Use synthetic imports with several invalid rows and a valid import. Before running, require the candidate to identify the first bad row and the reason, preserve valid imports and never print private fields. Grade the actual diagnostic and exit status. A shorter message that omits the row fails. If neither version ever reaches the failing row, the comparison tells you nothing about the instruction.
