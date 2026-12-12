# Prose checks

Vale scans English prose locally. The Python wrapper summarizes its output without rewriting text or calling an LLM. Counts tell you where to look. They don't score the writing or establish who wrote it.

Install [Vale](https://vale.sh/docs/install) 3.20 or newer once (`brew install vale` on macOS). Python 3.9 or newer is sufficient. Ordinary scans require no network or package sync. The explicit configuration ignores host-global Vale styles.

```bash
python3 "<skill-base-dir>/scripts/prose-check.py" draft.md
python3 "<skill-base-dir>/scripts/prose-check.py" draft.md --details StockWords
python3 "<skill-base-dir>/scripts/prose-check.py" draft.md --details all --max-findings 50
python3 "<skill-base-dir>/scripts/prose-check.py" --explain Contrasts
python3 "<skill-base-dir>/scripts/prose-check.py" draft.md --json
```

Use `-` for stdin. Markdown is the default, even for plain prose. The bundled Markdown checks skip frontmatter, code, link destinations, and blockquotes. Use `--format txt` to treat markup as prose. Keep quotations intact even when a rule matches.

## Optional reviews

Add `--profile deep` for a closer read without downloading anything. It checks for comparisons without a baseline, vague sources, stacked hedges, strings of nouns, repeated short sentences and repeated three-part lists. These six checks adapt [ai-tells](https://github.com/tbhb/vale-ai-tells/tree/v1.37.0) under its [MIT license](../styles/HumanizerDeep/LICENSE).

```bash
python3 "<skill-base-dir>/scripts/prose-check.py" draft.md --profile deep
python3 "<skill-base-dir>/scripts/prose-check.py" draft.md --profile deep --details HumanizerDeep.StackedHedges
```

For other profiles, install just the ones you need. Only `--install` downloads packages. It verifies pinned GitHub releases against their SHA-256 hashes and stores them under `$XDG_CACHE_HOME/mk-skills/humanizer` (default `~/.cache/mk-skills/humanizer`). It doesn't read your draft or change global Vale settings. Use Vale 3.23+ for all profiles.

```bash
python3 "<skill-base-dir>/scripts/prose-check.py" --install clarity instructions docs
python3 "<skill-base-dir>/scripts/prose-check.py" draft.md --profile deep --profile clarity
python3 "<skill-base-dir>/scripts/prose-check.py" SKILL.md --profile instructions
python3 "<skill-base-dir>/scripts/prose-check.py" guide.md --profile docs --doc-type how-to
```

| Profile | When to use it | Vale styles |
|---|---|---|
| `clarity` | Check an RFC for hidden verbs, jargon and double negatives. Preserve contract language. | PlainLanguage |
| `instructions` | Check agent instructions for vague commands or conflicting guidance. | Prompts |
| `docs` | Check links, headings and alt text. Add `--doc-type tutorial`, `how-to`, `reference` or `explanation` when the Markdown page has one clear purpose. | A11y, optionally one Diataxis style |
| `international` | Find idioms and ambiguous wording before translation. | GlobalEnglish |
| `ux` | Review errors and confirmations. To check button labels in locale files, use `--profile ux` alone with `--format json` or `--format yml`. | Microcopy |
| `grammar` | Proofread a final draft. | Harper |

Repeat `--profile` to combine reviews. For Markdown and text, these run alongside the default checks. Some external rules inspect raw markup, including skill frontmatter. Locale files use only Microcopy's I18n view. A missing or incomplete package stops the scan with exit 2. Run the suggested install command separately or omit that profile.

## Reading the report

Findings appear in source order, up to 20 by default. Counts include omitted matches. Excerpts stop at 240 characters. `--details RULE` selects a single rule. Use the full name for profiles, e.g. `PlainLanguage.HiddenVerbs`. `--explain RULE` prints [catalog examples](signs-of-ai-writing.md) for default rules only.

The nine default checks keep their usual tiers:

| Tier | Rules | Treatment |
|---|---|---|
| Strong | StageOpeners, ChatResidue, StockPhrases | Show locations and matched text. Review in context; no automatic replacements. |
| Weak | SetupReveals, StockWords, Contrasts, Hedges, Dashes, Bold | Show counts, then drill down when a cluster or the writer's preferences warrants it. |

Profile findings include a location and a suggestion, even when the upstream style calls a match an error. In `--json` output, `profiles` lists the requested profiles and `advisory` counts their matches separately from `strong` and `weak`. Each advisory finding includes `profile` and `message` instead of a catalog section. Keep the original if a suggestion changes a claim, loses a qualification or doesn't fit the writer.

Edit `styles/Humanizer/*.yml` to adjust words, regex patterns, exceptions, or severity. `warning` produces strong details; `suggestion` produces weak counts. Add a `rules.json` entry pointing to the applicable catalog section when adding a rule. Use [Vale's existence rules](https://docs.vale.sh/checks/existence) for word lists and patterns, and scoped rules for formatting. Preserve `~text.frontmatter` on general prose rules. Run `python3 -B tests/humanizer/test_prose_check.py -v` from the mk-skills source repository after changing configuration.

Exit 0 means the scan succeeded, including scans with findings. Exit 2 means it failed, so don't report a clean scan.
