#!/usr/bin/env python3
"""Review English prose locally with Vale. Scans never install packages or edit the input."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import vale_profiles


SKILL = Path(__file__).resolve().parents[1]
CONFIG = SKILL / '.vale.ini'
PROFILES = {'deep': ('HumanizerDeep',), **vale_profiles.PROFILES}
DOC_TYPES = {'tutorial': 'Tutorial', 'how-to': 'HowTo',
             'reference': 'Reference', 'explanation': 'Explanation'}


def rule_name(value, rules):
    name = value if '.' in value else 'Humanizer.' + value
    if name not in rules:
        raise ValueError('Unknown or inactive rule: {}. Use its full name and enable its profile.'.format(value))
    return name


def explain(name, rules):
    section = rules[name]['section']
    catalog = (SKILL / 'references/signs-of-ai-writing.md').read_text(encoding='utf-8')
    match = re.search(r'^### {}\. .*?(?=^## |^### |\Z)'.format(section),
                      catalog, re.MULTILINE | re.DOTALL)
    if not match:
        raise ValueError('Catalog section {} is missing'.format(section))
    return match.group().strip()


def scan(source, extension, vale, config):
    # stdin avoids Vale interpreting a missing path as literal prose. Explicit
    # config and --no-global keep the report independent of a host's house style.
    command = [vale, '--no-global', '--config', str(config),
               '--output=JSON', '--minAlertLevel=suggestion', '--no-exit',
               '--ext=' + extension]
    result = subprocess.run(command, input=source, text=True, encoding='utf-8',
                            capture_output=True, timeout=60)
    if result.returncode:
        raise ValueError('Vale failed ({}): {}'.format(
            result.returncode, (result.stderr or result.stdout).strip()[:2000]))
    try:
        payload = json.loads(result.stdout)
        if not isinstance(payload, dict):
            raise ValueError('expected an object')
        alerts = []
        for records in payload.values():
            if not isinstance(records, list):
                raise ValueError('expected alert lists')
            for item in records:
                if (not isinstance(item, dict)
                        or not isinstance(item.get('Check'), str)
                        or item.get('Severity') not in ('suggestion', 'warning', 'error')
                        or not isinstance(item.get('Match'), str)
                        or not isinstance(item.get('Message'), str)
                        or not isinstance(item.get('Line'), int)
                        or not isinstance(item.get('Span'), list)
                        or len(item['Span']) != 2
                        or not all(isinstance(n, int) for n in item['Span'])):
                    raise ValueError('invalid alert')
                alerts.append(item)
        return alerts
    except (ValueError, TypeError) as error:
        raise ValueError('Invalid Vale JSON: {}'.format(error)) from error


def profile_config(path, root, styles, extension):
    # Retain the bundled Markdown exclusions even when loading a different styles tree.
    header = CONFIG.read_text(encoding='utf-8').partition('[')[0]
    header = re.sub(r'(?m)^StylesPath = .*$', lambda _: 'StylesPath = ' + str(root), header)
    section = '[*.{}]\nBasedOnStyles = {}\n'.format(extension, ', '.join(styles))
    if extension in ('json', 'yml'):
        section += 'View = I18n\n'
    path.write_text(header + section, encoding='utf-8')


def review(args, source, rules):
    extension = '.' + args.format
    if not args.profile:
        return scan(source, extension, args.vale, CONFIG)

    external = [p for p in args.profile if p != 'deep']
    styles = {style: p for p in external for style in PROFILES[p]}
    if args.doc_type:
        styles[DOC_TYPES[args.doc_type]] = 'docs'
    groups = []
    if args.format in ('md', 'txt'):
        bundled = {'Humanizer': None}
        if 'deep' in args.profile:
            bundled['HumanizerDeep'] = 'deep'
        groups.append((SKILL / 'styles', bundled))
    if external:
        groups.append((vale_profiles.styles_path(external), styles))

    alerts = []
    with tempfile.TemporaryDirectory() as directory:
        config = Path(directory) / '.vale.ini'
        for root, active in groups:
            for style, profile in active.items():
                if not profile:
                    continue
                for path in (root / style).glob('*.yml'):
                    rules[style + '.' + path.stem] = {'profile': profile}
            profile_config(config, root, active, args.format)
            alerts.extend(scan(source, extension, args.vale, config))
    return alerts


def report(alerts, source_name, details, limit, rules):
    alerts.sort(key=lambda a: (a['Line'], a['Span'][0], a['Check']))
    unknown = {a['Check'] for a in alerts} - rules.keys()
    if unknown:
        raise ValueError('Unindexed Vale rules: ' + ', '.join(sorted(unknown)))
    counts = Counter()
    tiers = {'strong': Counter(), 'weak': Counter(), 'advisory': Counter()}
    findings = []
    selected = 0
    for alert in alerts:
        name = alert['Check']
        counts[name] += 1
        profile = rules[name].get('profile')
        tier = 'advisory' if profile else 'weak' if alert['Severity'] == 'suggestion' else 'strong'
        tiers[tier][name] += 1
        if (details is None and tier == 'weak') or details not in (None, 'all', name):
            continue
        selected += 1
        if selected <= limit:
            finding = {'rule': name, 'line': alert['Line'], 'columns': alert['Span'],
                       'match': alert['Match'][:240], 'match_truncated': len(alert['Match']) > 240,
                       **rules[name]}
            if profile:
                finding['message'] = alert['Message'][:500]
            findings.append(finding)
    return {'schema_version': 1, 'source': source_name, 'engine': 'Vale',
            'counts': dict(sorted(counts.items())), **tiers,
            'findings': findings, 'omitted_findings': max(0, selected - limit)}


def render(result):
    lines = ['Humanizer cues: {} strong, {} weak. Matches need context.'.format(
        sum(result['strong'].values()), sum(result['weak'].values()))]
    if result.get('profiles'):
        lines.append('Advisory ({}): {} matches.'.format(
            ', '.join(result['profiles']), sum(result['advisory'].values())))
    for finding in result['findings']:
        lines.append('{}:{}:{} {} {}'.format(
            result['source'], finding['line'], finding['columns'][0],
            finding['rule'], json.dumps(finding['match'], ensure_ascii=False)))
        if 'message' in finding:
            lines.append('  ' + finding['message'])
    if result['weak']:
        lines.append('Weak counts: ' + ', '.join(
            '{}={}'.format(rule, count) for rule, count in result['weak'].items()))
    if result['omitted_findings']:
        lines.append('{} selected matches omitted; raise --max-findings to see more.'.format(
            result['omitted_findings']))
    lines.append('Use --details RULE for matches, --explain RULE for Humanizer catalog guidance.')
    return '\n'.join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', nargs='?', help='Markdown/text file, or - for stdin')
    parser.add_argument('--profile', action='append', choices=PROFILES, default=[],
                        help='add advisory checks; repeat to combine. deep is bundled')
    parser.add_argument('--install', nargs='+', choices=vale_profiles.PROFILES,
                        help='download pinned packages for these profiles, without scanning')
    parser.add_argument('--doc-type', choices=DOC_TYPES,
                        help='add one Diataxis style to --profile docs (Markdown)')
    parser.add_argument('--format', choices=('md', 'txt', 'json', 'yml'), default='md',
                        help='default md; json and yml are locale files for ux only')
    parser.add_argument('--details', metavar='RULE', help='one rule or all; default strong and advisory cues')
    parser.add_argument('--explain', metavar='RULE', help='print one bundled Humanizer catalog section')
    parser.add_argument('--max-findings', type=int, default=20)
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--vale', default='vale', help='Vale executable path')
    args = parser.parse_args(argv)
    args.profile = list(dict.fromkeys(args.profile))
    try:
        if args.install:
            if args.file or args.profile or args.doc_type or args.explain or args.details or args.json:
                parser.error('--install is a separate setup step, not a scan')
            print('Installed Vale styles in', vale_profiles.install(args.install))
            return 0
        if args.doc_type and ('docs' not in args.profile or args.format != 'md'):
            parser.error('--doc-type requires --profile docs and Markdown input')
        if args.format in ('json', 'yml') and set(args.profile) != {'ux'}:
            parser.error('locale files require --profile ux alone')
        rules = json.loads((SKILL / 'rules.json').read_text(encoding='utf-8'))
        if args.explain:
            print(explain(rule_name(args.explain, rules), rules))
            return 0
        if not args.file:
            parser.error('provide a file or - for stdin')
        if args.max_findings < 1:
            parser.error('--max-findings must be positive')
        source = sys.stdin.read() if args.file == '-' else Path(args.file).read_text(encoding='utf-8')
        alerts = review(args, source, rules)
        details = args.details
        if details and details != 'all':
            details = rule_name(details, rules)
        result = report(alerts, args.file, details, args.max_findings, rules)
        if args.profile:
            result['profiles'] = args.profile
            if args.doc_type:
                result['doc_type'] = args.doc_type
        else:
            del result['advisory']
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else render(result))
        return 0
    except FileNotFoundError as error:
        print('prose-check: file or Vale executable missing: {}. Install Vale 3.20+ to scan.'.format(
            error.filename), file=sys.stderr)
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        print('prose-check: {}'.format(error), file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main())
