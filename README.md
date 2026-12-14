# mk-skills

A portable, curated software-development skill set for Codex and Claude Code. Selective invocation is the default: load a skill when its trigger clearly matches, and scale ceremony to the task's risk. Strict mode adds explicit sequencing and verification without changing the skills or requiring external workflow.

## Curated skills

The core set covers `clarifying-work`, `adversarial-refinement`, `specifying-work`, `planning-work`, `designing-tests`, `test-driven-development`, `diagnosing-bugs`, `investigating-incidents`, `implementing-work`, `reviewing-code`, `handling-review-feedback`, `verifying-work`, `handing-off-work`, `strict-mode`, and `curating-skills`. Supporting skills add `analyzing-codebase`, `auditing-instructions`, `building-verification-harnesses`, `designing-control-loops`, `data-spelunking`, `learning-from-mistakes`, `humanizer`, `zellij-agent-herder`, `personal-writing-style`, `subagent-artifact-discipline`, and `mk-skills-setup`.

Use [`designing-control-loops`](skills/designing-control-loops/SKILL.md) for recurring maintenance, such as [migrating obsolete imports](skills/designing-control-loops/references/worked-example.md) one reviewable change at a time. It separates measurement, selection, action and verification. Designing a loop doesn't schedule it.

Substantial plans and PR descriptions start with a [visual overview](skills/planning-work/references/visual-overview.md) of the affected system. The prose below explains the decisions, evidence and tradeoffs. See [PR preparation](skills/implementing-work/references/pr-preparation.md) for an example.

Use [`mk-skills-setup`](skills/mk-skills-setup/SKILL.md) to install shared guidance and opt out of individual rules per target.

If you know the symptoms but not what to call the problem, ask [`clarifying-work`](skills/clarifying-work/SKILL.md) to [reframe it](skills/clarifying-work/references/reframing.md). It checks which explanations fit and where analogies to other systems break down.

Use [`auditing-instructions`](skills/auditing-instructions/SKILL.md) to find redundant agent rules, check what tools already enforce and decide which instructions need a [blind comparison](skills/auditing-instructions/references/blind-comparison.md) before removal. An audit doesn't edit the files.

[`designing-tests`](skills/designing-tests/SKILL.md) chooses what to observe, what data to use, and what to assert so a behavioral test catches a specific regression. Use it for test design on its own or before a red-green slice with `test-driven-development`.

[`learning-from-mistakes`](skills/learning-from-mistakes/SKILL.md) turns PR feedback and coding-agent session evidence into focused skill or workflow improvements. It includes a paginated GitHub comment collector and guidance for preserving ratings, deduplicating summaries, and distinguishing observed failures from inferred causes. Claude, Codex, Jcode, and other session formats have an analysis workflow and an extension point for future collectors.

`analyzing-codebase` activates when work enters an unfamiliar repository or subsystem. Its `for-testing` mode produces evidence-backed system, property, and test-topology artifacts under `docs/code-analysis/` without committing the result to Antithesis, fast-check, Hegel, or a conventional test runner too early. Mode names are optional routing hints, not required invocation syntax. Its agent-readiness mode is an explicitly requested audit of cold startup, scoped validation, and documentation reliability, not a default step for every repository visit.

[`building-verification-harnesses`](skills/building-verification-harnesses/SKILL.md) builds or maintains a reusable project-local way to drive the real product and retain evidence. Use it when that capability is requested or missing, not for ordinary completion checks. Construction proves the generated procedure on a real user journey. Maintenance distinguishes documentation drift, harness defects, and product regressions, keeps unexercised features visible, and preserves evidence through owned-resource cleanup.

`zellij-agent-herder` is also included for optional pane orchestration. It and the curated workflow are bidirectionally independent: every curated skill works without zellij, and the herder works without strict mode or the curated skills. When independent tasks benefit from peers, the peer-ready plans make pairing low effort; sequential execution remains fully supported.

## Codex plugin

Install or link this repository through the Codex plugin workflow so `.codex-plugin/plugin.json`, `skills/`, `hooks/`, `lib/`, and `config/` remain together. Before trusting the plugin, review [`hooks/hooks.json`](hooks/hooks.json), [`hooks/run-hook.js`](hooks/run-hook.js), and [`hooks/artifact-discipline.js`](hooks/artifact-discipline.js). The artifact entrypoint delegates to the installable [`subagent-artifact-discipline`](skills/subagent-artifact-discipline/SKILL.md) runtime. The synchronous `SessionStart` hook reads the documented event fields, loads the shared local policy, and writes context JSON. The subagent hooks are described below.

Choose a profile with an environment override:

```bash
MK_SKILLS_MODE=strict|selective|off
```

Use one concrete value, for example `MK_SKILLS_MODE=strict codex`. Until reasoning effort becomes a stable hook field, pair a low-reasoning Codex profile with `strict` explicitly. Mode selection does not inspect transcripts. `off` disables policy injection but leaves skills available for explicit use.

Without an override, conservative small-model markers (`mini`, `nano`, and `haiku`) and legacy GPT-3.x, Claude 2, and Claude 3 families select strict mode automatically. Other and unknown model identifiers remain selective; adjust `config/mode-policy.json` when a host introduces a new stable model family.

## Claude Code plugin

Add the repository as a marketplace, then install its plugin:

```text
/plugin marketplace add anateus/mk-skills
/plugin install mk-skills@mk-skills
```

The current Claude Code CLI also supports this one-step install:

```text
/plugin install mk-skills --marketplace anateus/mk-skills
```

The marketplace catalog lists this repository root (`./`) as the `mk-skills` plugin source. The `.claude-plugin/marketplace.json` and `.claude-plugin/plugin.json` manifests provide the marketplace and plugin metadata. Claude Code discovers skills from the plugin, so invoke them by namespaced name, for example `/mk-skills:planning-work`.

The plugin uses [`hooks/hooks.json`](hooks/hooks.json), shared with Codex. The hook declarations expand `CLAUDE_PLUGIN_ROOT` or `PLUGIN_ROOT`; the runner resolves `PLUGIN_ROOT` first, then `CLAUDE_PLUGIN_ROOT`. Node.js is required to run the hooks. Review the hook commands before enabling the plugin. No extra hook declaration is needed.

For local marketplace development, add this checkout, validate the marketplace and plugin manifests with strict checks, then install the plugin from the local marketplace:

```bash
claude plugin marketplace add ./path/to/mk-skills
claude plugin validate --strict ./path/to/mk-skills
claude plugin validate --strict ./path/to/mk-skills/.claude-plugin/plugin.json
claude plugin install mk-skills@mk-skills
```

Restart Claude Code after plugin updates to load the new version. To update a marketplace installation, refresh the catalog and then update the plugin:

```text
/plugin marketplace update mk-skills
/plugin update mk-skills@mk-skills
```

Release the Claude `.claude-plugin/plugin.json` version in alignment with the Codex `.codex-plugin/plugin.json` version. Initially, bump both versions together for each release.

## Subagent artifacts

Codex and Claude Code use the same `SubagentStart` and `SubagentStop` runner. At start, the hook gives the subagent a path for detailed findings. At stop, it keeps an existing non-empty artifact or writes the subagent's final response there as a fallback. If neither exists, the hook asks the subagent to continue once. It never reads a transcript and never changes tool permissions.

Artifacts default to:

```text
${TMPDIR}/mk-skills/agent-artifacts/<session_id>/<agent_id>/findings.md
```

Set `MK_SKILLS_ARTIFACT_DIR` to an absolute directory to change the root. Set `MK_SKILLS_ARTIFACT_DISCIPLINE=off` to disable both lifecycle hooks. The plugin does not delete artifacts, so users who choose a persistent root must manage retention. Review the [runner](skills/subagent-artifact-discipline/scripts/artifact-discipline.js) and its [configuration](skills/subagent-artifact-discipline/config/artifact-discipline.json) before trusting this behavior.

For a global skills installation, wire the artifact hooks into both hosts once:

```bash
pnpx skills add anateus/mk-skills --skill subagent-artifact-discipline --agent codex claude-code -g -y
bash "$HOME/.agents/skills/subagent-artifact-discipline/scripts/install-hooks.sh" --all
```

The installer preserves unrelated hooks and links Claude Code and Codex to the stable global skill path. Future updates replace the linked runtime in place:

```bash
pnpx skills update -g -y
```

Review the updated runner, then start new Claude Code and Codex sessions. Use Codex `/hooks` to confirm the hook is enabled; Codex requires another trust decision if its installed definition hash changes. Rerun the installer only after changing installation scope or when a release changes lifecycle event wiring. `pnpx skills update` updates skill directories only, so it does not update a separately cached plugin installation.

Use either plugin-provided artifact hooks or the standalone installer. Enabling both runs the same lifecycle handler twice. The plugin's artifact hooks are enabled by default, so choose the standalone installer only when you are not using the plugin.

The update command does not install skills added to the repository after your original installation. If `subagent-artifact-discipline` is not present under `~/.agents/skills`, run the one-time `skills add` command above before the installer.

For a project-only skills installation without hooks, use `pnpx skills add anateus/mk-skills`. Don’t install skills separately with that command when using the plugin, or you may get duplicate skill entries. Ordinary execution skills work offline after installation. Humanizer can download optional Vale packages during explicit setup. [`curating-skills`](skills/curating-skills/SKILL.md) requires network access and an mk-skills source checkout to review pinned sources and produce a manual merge report without overwriting local skills.

## Validate

Humanizer uses optional [Vale checks](skills/humanizer/references/prose-checks.md). Install Vale 3.20+ (`brew install vale` on macOS), then run `python3 skills/humanizer/scripts/prose-check.py draft.md`. Add `--profile deep` for six more checks without a download. For a focused review, install a profile once (`--install clarity`), then select it with `--profile clarity`. Scans stay local and never rewrite files.

Install the contract-inventory test dependencies once (Node 22.12+, Python 3.9+ for scanning, and an isolated Python 3.12 environment for model generation), then run repository-owned hook, structure, helper, curation, Humanizer, evaluation-runner, and bundled Python/shell checks, optional plugin-schema validation, and the diff check:

```bash
npm --prefix skills/analyzing-codebase/scripts/contract-inventory ci --ignore-scripts --no-audit --no-fund
uv venv --python 3.12 skills/analyzing-codebase/scripts/contract-inventory/.venv-generation
uv pip install --python skills/analyzing-codebase/scripts/contract-inventory/.venv-generation/bin/python -r skills/analyzing-codebase/scripts/contract-inventory/generation-requirements.lock
node scripts/validate.js
```

Set `PLUGIN_VALIDATOR=/path/to/validate_plugin.py` to select a validator. The plugin-schema check reports whether it skipped because the validator file is absent or because PyYAML is unavailable; PyYAML is not required by installed skills. Repository-owned checks continue.

Humanizer integration checks report a skip if Vale is absent. Static tests do not establish agent behavior. Use the [forward-test guide](docs/validation/skill-activation-forward-tests.md) for pinned baseline/candidate runs and native discovery checks before release.

For Zellij pane-title status and auto-diff setup, read [`lifecycle-hooks.md`](skills/zellij-agent-herder/references/lifecycle-hooks.md). Those hooks are optional and independent of both host adapters above.

### Optional zellij-agent-herder setup

The herder opens origin-aware Hunk review streams with worktree roll-up for Claude/Codex work on request. It requires a recent Zellij build containing [`new-pane --no-focus`](https://github.com/zellij-org/zellij/pull/5346) and Hunk 0.17 or newer for live diffs. Because builds containing that post-release change can still report `0.45.0`, verify the flag with `zellij action new-pane --help`.

The pane-title status and origin-tracking features use Claude Code and Codex lifecycle hooks. Review streams are not opened automatically; the helpers do that when you ask. Install both host configurations once:

```bash
bash "<skill-base-dir>/scripts/install-hooks.sh" --all
```

The installer is idempotent, backs up changed `~/.claude/settings.json` and `~/.codex/hooks.json`, and preserves unrelated hooks. Use `--uninstall --all` for ownership-scoped removal. In the next Codex interactive session, use `/hooks` to trust the installed definitions.

To share host-neutral guidance and the `claude_code` Hindsight bank across Claude and Codex after the official Hindsight Codex integration is already installed:

```bash
bash "<skill-base-dir>/scripts/setup-shared-agent-config.sh"
```

This backs up changed personal configuration, keeps credentials intact, imports `~/.agents/AGENTS.md` into Claude, and symlinks Codex to the same guidance. It does not download missing Hindsight hooks during ordinary setup. Read [`shared-agent-config.md`](skills/zellij-agent-herder/references/shared-agent-config.md) for prerequisites and verification behavior; hook uninstall applies only to the Zellij-owned entries described above. Read [`worktree-review-streams.md`](skills/zellij-agent-herder/references/worktree-review-streams.md) for fixed-base worktree and live Hunk operation.

If an official Codex integration already exists in a trusted local checkout, install it without downloading:

```bash
bash "<skill-base-dir>/scripts/setup-shared-agent-config.sh" --hindsight-source <official-codex-integration-dir>
```

The source must contain regular `hooks/hooks.json`, `settings.json`, and `scripts/` content with the required lifecycle hook groups. The installer rejects symlinks and malformed structure, stages a local copy under `~/.hindsight/codex`, substitutes its installed scripts path, and then applies the shared configuration.
