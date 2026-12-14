const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync } = require('node:child_process');

const root = path.resolve(__dirname, '../..');
const setup = path.join(root, 'skills/mk-skills-setup');
const helper = path.join(setup, 'scripts/merge-guidance.py');
const guidance = fs.readFileSync(path.join(setup, 'assets/agents-guidance.md'), 'utf8').trim();
const begin = '<!-- BEGIN mk-skills:agent-guidance (managed block — edits between the markers are overwritten on re-run) -->';
const end = '<!-- END mk-skills:agent-guidance -->';

function run(target, ...flags) {
  const result = spawnSync('python3', [helper, '--target', target, ...flags], { encoding: 'utf8' });
  assert.equal(result.status, 0, result.stderr || result.stdout);
  return result.stdout;
}

function temporaryTarget(t) {
  const directory = fs.mkdtempSync(path.join(process.env.JCODE_SCRATCH_DIR || os.tmpdir(), 'guidance-test-'));
  t.after(() => fs.rmSync(directory, { recursive: true, force: true }));
  return path.join(directory, 'AGENTS.md');
}

test('AgentPlan policy defaults to native plans and gates shared-board work', () => {
  const policy = guidance.match(/<important if="you are choosing how to track or coordinate work">([\s\S]*?)<\/important>/);
  assert.ok(policy, 'selection block exists');
  assert.match(policy[1], /Default to native todos\/plans/);
  assert.match(policy[1], /when requested, resuming an active AgentPlan assignment, or filling a concrete need current tools don't meet/);
  assert.match(policy[1], /Multiple steps, delegation, multiple harnesses, or an old board alone aren't reasons/);
  assert.match(policy[1], /--agent <harness-and-pane> --timeout <seconds>/);
  assert.match(policy[1], /Keep human actions human-owned/);
  assert.match(policy[1], /Preparing context doesn't authorize claiming or completing them/);
  assert.match(policy[1], /don't mirror backlogs or status updates/);
  assert.match(policy[1], /external tracker owns issues and team updates/);
});

test('peer storage and board-write preflight are conditional on choosing AgentPlan', () => {
  const peer = fs.readFileSync(path.join(root, 'skills/zellij-agent-herder/references/peer-agents.md'), 'utf8');
  const section = peer.split('### Codex peers that share AgentPlan\n')[1].split('\n## Workflows')[0];
  assert.match(section, /preflight below only when peers use AgentPlan/);
  assert.match(section, /Skip this section when native plans or another coordinator suffice/);
  assert.ok(section.indexOf('only when peers use AgentPlan') < section.indexOf('agentplan_roots='));
  assert.match(section, /agentplan note <project>/, 'real write preflight remains available after selection');
});

test('setup previews without writing, then replaces only its managed block and converges', (t) => {
  const target = temporaryTarget(t);
  const before = '# Local instructions\n\nKeep this prefix.\n\n';
  const after = '\n## Human questions and actions\n\nKeep this human-view policy.\n';
  const old = `${before}${begin}\nOld mandatory board policy.\n${end}\n${after}`;
  fs.writeFileSync(target, old);

  assert.match(run(target), /Dry-run only/);
  assert.equal(fs.readFileSync(target, 'utf8'), old);
  assert.equal(fs.existsSync(`${target}.bak`), false);

  run(target, '--apply');
  const expected = `${before}${begin}\n${guidance}\n${end}\n${after}`;
  assert.equal(fs.readFileSync(target, 'utf8'), expected);
  assert.equal(fs.readFileSync(`${target}.bak`, 'utf8'), old);
  assert.match(run(target, '--apply'), /up to date/);
  assert.equal(fs.readFileSync(target, 'utf8'), expected);
  assert.equal(fs.readFileSync(`${target}.bak`, 'utf8'), old);
});

test('setup appends selected guidance without changing existing local instructions', (t) => {
  const target = temporaryTarget(t);
  const local = '# Native work\n\nUse the current human view.\n';
  fs.writeFileSync(target, local);
  run(target, '--apply');
  assert.equal(fs.readFileSync(target, 'utf8'), `${local.trimEnd()}\n\n${begin}\n${guidance}\n${end}\n`);
});

const ruleNames = [
  'reframe', 'project-evidence', 'sampling', 'verification',
  'prose', 'delegation', 'data-search', 'tracking',
];
const rules = Array.from(guidance.matchAll(/<important if="[^"]+">[\s\S]*?<\/important>/g), (match) => match[0]);

function expectedBlock(excluded = []) {
  const selected = new Set(excluded);
  const preference = selected.size
    ? `<!-- mk-skills:exclude=${ruleNames.filter((name) => selected.has(name)).join(',')} -->\n`
    : '';
  return `${begin}\n${preference}${rules.filter((_, index) => !selected.has(ruleNames[index])).join('\n\n')}${selected.size === ruleNames.length ? '' : '\n'}${end}`;
}

function rawRun(...args) {
  return spawnSync('python3', [helper, ...args], { encoding: 'utf8' });
}

test('exclusions preview exactly what apply writes, persist per target, replace and clear', (t) => {
  const target = temporaryTarget(t);
  const other = path.join(path.dirname(target), 'CLAUDE.md');
  const before = '# Personal instructions\n\nKeep my prefix.\n\n';
  const after = '\n\n## Personal notes\n\nKeep my suffix.\n';
  const original = `${before}${begin}\nOld managed text.\n${end}${after}`;
  fs.writeFileSync(target, original);
  fs.writeFileSync(other, '# Other target\n');

  const flags = ['--exclude', 'tracking', '--exclude', 'sampling', '--exclude', 'tracking'];
  const preview = run(target, ...flags);
  assert.equal(fs.readFileSync(target, 'utf8'), original);
  assert.equal(fs.existsSync(`${target}.bak`), false);
  const applied = run(target, ...flags, '--apply');
  const previewDiff = preview.split('\nDry-run only.')[0];
  assert.ok(applied.startsWith(`${previewDiff}\n`), 'preview diff matches the applied diff');
  const selected = `${before}${expectedBlock(['sampling', 'tracking'])}${after}`;
  assert.equal(fs.readFileSync(target, 'utf8'), selected);
  assert.equal(fs.readFileSync(`${target}.bak`, 'utf8'), original);

  run(other, '--apply');
  assert.equal(fs.readFileSync(other, 'utf8'), `# Other target\n\n${expectedBlock()}\n`);
  const drifted = selected.replace(rules[0], 'Manual managed-content drift.');
  fs.writeFileSync(target, drifted);
  run(target, '--apply');
  assert.equal(fs.readFileSync(target, 'utf8'), selected);
  assert.equal(fs.readFileSync(`${target}.bak`, 'utf8'), drifted);
  assert.match(run(target, '--apply'), /up to date/);

  run(target, '--exclude', 'prose', '--apply');
  assert.equal(fs.readFileSync(target, 'utf8'), `${before}${expectedBlock(['prose'])}${after}`);
  assert.equal(fs.readFileSync(`${target}.bak`, 'utf8'), selected);
  run(target, '--clear-exclusions', '--apply');
  assert.equal(fs.readFileSync(target, 'utf8'), `${before}${expectedBlock()}${after}`);
  assert.equal(fs.readFileSync(other, 'utf8'), `# Other target\n\n${expectedBlock()}\n`);
});

test('a filtered refresh preserves local CRLF text and whitespace', (t) => {
  const target = temporaryTarget(t);
  const prefix = 'Personal notes.  \r\n\r\n';
  const suffix = '\r\n\r\nKeep this local rule.  ';
  const filtered = expectedBlock(['prose']).replaceAll('\n', '\r\n');
  fs.writeFileSync(target, `${prefix}${begin}\r\nOld.\r\n${end}${suffix}`);
  run(target, '--exclude', 'prose', '--apply');
  assert.equal(fs.readFileSync(target, 'utf8'), `${prefix}${filtered}${suffix}`);
  assert.match(run(target, '--apply'), /up to date/);
});

test('all rules can be excluded and saved for subsequent runs', (t) => {
  const target = temporaryTarget(t);
  fs.writeFileSync(target, 'Personal.\n');
  run(target, ...ruleNames.flatMap((name) => ['--exclude', name]), '--apply');
  const expected = `Personal.\n\n${expectedBlock(ruleNames)}\n`;
  assert.equal(fs.readFileSync(target, 'utf8'), expected);
  assert.match(run(target, '--apply'), /up to date/);
  assert.equal(fs.readFileSync(target, 'utf8'), expected);
});

test('invalid exclusions, stored preferences and managed markers never write or back up', (t) => {
  const target = temporaryTarget(t);
  const backup = `${target}.bak`;
  const valid = `${begin}\n${guidance}\n${end}\n`;
  const invalidCases = [
    [valid, ['--exclude', 'not-a-rule']],
    [valid, ['--exclude', 'sampling', '--clear-exclusions']],
    [`${begin}\n<!-- mk-skills:exclude=unknown -->\n${guidance}\n${end}\n`, []],
    [`${begin}\n<!-- mk-skills:exclude=unknown -->\n${guidance}\n${end}\n`, ['--clear-exclusions']],
    [`${begin}\n<!-- mk-skills:exclude=unknown -->\n${guidance}\n${end}\n`, ['--exclude', 'sampling']],
    [`${begin}\n<!-- mk-skills:exclude=sampling, -->\n${guidance}\n${end}\n`, []],
    [`${begin}\n<!-- mk-skills:exclude=sampling, sampling -->\n${guidance}\n${end}\n`, []],
    [`${begin}\n<!-- mk-skills:exclude=sampling -->\n<!-- mk-skills:exclude=prose -->\n${guidance}\n${end}\n`, []],
    [`${begin}\n${guidance}\n`, []],
    [`${guidance}\n${end}\n`, []],
    [`${end}\n${guidance}\n${begin}\n`, []],
    [`${valid}${valid}`, []],
  ];
  for (const [content, flags] of invalidCases) {
    fs.writeFileSync(target, content);
    fs.writeFileSync(backup, 'Existing backup must survive.\n');
    for (const apply of [[], ['--apply']]) {
      const result = rawRun('--target', target, ...flags, ...apply);
      assert.notEqual(result.status, 0, `accepted invalid input: ${JSON.stringify(flags)} ${content.slice(0, 120)}`);
      assert.equal(fs.readFileSync(target, 'utf8'), content);
      assert.equal(fs.readFileSync(backup, 'utf8'), 'Existing backup must survive.\n');
    }
  }
  for (const flags of [['--exclude', 'sampling'], ['--clear-exclusions']]) {
    assert.notEqual(rawRun(...flags).status, 0, 'exclusion options require a target');
  }
});
