"""Install pinned, optional Vale styles into an isolated local cache.

Only explicit installation downloads files. A change to the release pins or
archive layouts gets a new cache, so scans never mix versions.
"""

import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import tempfile
import zipfile


PROFILES = {
    'clarity': ('PlainLanguage',),
    'instructions': ('Prompts',),
    'docs': ('A11y',),
    'international': ('GlobalEnglish',),
    'ux': ('Microcopy',),
    'grammar': ('Harper',),
}

# (URL, SHA-256, archive prefix -> styles-root prefix).  Only the styles we
# expose and their resources are installed. In particular, the two unrelated
# Strict styles must not collide or be enabled accidentally.
PACKAGES = {
    'PlainLanguage': (
        'https://github.com/vale-cli/PlainLanguage/releases/download/v0.1.0/PlainLanguage.zip',
        '64657de3e00f902a6e73ad66badb2da05bec62aa9cb1b7e7e5f0a9596bd071b2',
        (('PlainLanguage/styles/PlainLanguage/', 'PlainLanguage/'),),
    ),
    'Prompts': (
        'https://github.com/jdkato/prompts/releases/download/v0.1.1/Prompts.zip',
        'e06ee5b57e7f690f93c26a4cc1e644869b9aa078dd3700bd9c944f3545cdf4d7',
        (('Prompts/', 'Prompts/'),),
    ),
    'A11y': (
        'https://github.com/jdkato/a11y/releases/download/v0.1.0/A11y.zip',
        'b1ea0cd32b50ca91621d27cd111da326d4e168b8a46550474a40f1784ea4e399',
        (('A11y/styles/A11y/', 'A11y/'),),
    ),
    'Diataxis': (
        'https://github.com/jdkato/diataxis/releases/download/v0.1.0/Diataxis.zip',
        '46d16f98b049d90fcf14f55b2b76f5c634f9a9477db3f53904934186ab23cc0b',
        tuple(('Diataxis/styles/{0}/'.format(name), name + '/')
              for name in ('Tutorial', 'HowTo', 'Reference', 'Explanation')),
    ),
    'GlobalEnglish': (
        'https://github.com/jdkato/global-english/releases/download/v0.1.0/GlobalEnglish.zip',
        '5c3c02597efabe99bc09224da2f532d4b7b8f1336f8fe1570cf82eb86775d327',
        (('GlobalEnglish/styles/GlobalEnglish/', 'GlobalEnglish/'),),
    ),
    'Microcopy': (
        'https://github.com/jdkato/microcopy/releases/download/v0.1.0/Microcopy.zip',
        '806a5469b54201543c4e0956644fc7518d738061bea31104b417d0fae4f4bdc6',
        (('Microcopy/styles/Microcopy/', 'Microcopy/'),
         ('Microcopy/styles/config/', 'config/')),
    ),
    'Harper': (
        'https://github.com/vale-cli/Harper/releases/download/v0.1.1/Harper.zip',
        'b6482e53bd1b02784b7b68703152e7bf3e80417e21a8d1fc30d6c433b014572d',
        (('Harper/styles/Harper/', 'Harper/'),
         ('Harper/styles/config/', 'config/')),
    ),
    'Std': (
        'https://github.com/vale-cli/Std/releases/download/v0.2.2/Std.zip',
        '02897dd9d428b31aec77c587c6b689b164f77b8da3d3cffe0cb931f301820bf3',
        (('Std/', 'Std/'),),
    ),
}

DEPENDENCIES = {'clarity': ('Std',), 'international': ('Std',), 'docs': ('Diataxis',)}


def _required(profiles):
    return sorted({name for p in profiles for name in PROFILES[p] + DEPENDENCIES.get(p, ())})


def _cache():
    base = os.environ.get('XDG_CACHE_HOME') or Path.home() / '.cache'
    version = hashlib.sha256(json.dumps(PACKAGES, sort_keys=True).encode()).hexdigest()[:16]
    return Path(base).expanduser().resolve() / 'mk-skills' / 'humanizer' / version


def _complete(root, name):
    try:
        files = json.loads((root / (name + '.json')).read_text(encoding='utf-8'))
        return isinstance(files, dict) and bool(files) and all(
            (root / 'styles' / path).stat().st_size == size for path, size in files.items())
    except (OSError, ValueError):
        return False


def styles_path(profiles):
    """Scan offline or fail before reporting a partial result."""
    root = _cache()
    if not all(_complete(root, name) for name in _required(profiles)):
        raise ValueError('Missing or incomplete Vale packages. Run prose-check.py --install '
                         + ' '.join(profiles))
    return root / 'styles'


def _unpack(name, stage):
    import urllib.request

    url, digest, mappings = PACKAGES[name]
    with urllib.request.urlopen(url, timeout=60) as response:
        content = response.read()
    if hashlib.sha256(content).hexdigest() != digest:
        raise ValueError('SHA-256 mismatch for ' + name)

    files = {}
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        for item in archive.infolist():
            if item.is_dir():
                continue
            for prefix, dest in mappings:
                if not item.filename.startswith(prefix):
                    continue
                relative = dest + item.filename[len(prefix):]
                if '..' in PurePosixPath(relative).parts or '\\' in relative or ':' in relative:
                    raise ValueError('Unsafe path in ' + name)
                target = stage / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open('xb') as stream:
                    stream.write(archive.read(item))
                files[relative] = item.file_size
                break
    for _, dest in mappings:
        if not any(path.startswith(dest) for path in files):
            raise ValueError('Missing {} in {}'.format(dest, name))
    return files


def install(profiles):
    """Publish each checksum-verified package's file list last, after its files."""
    root = _cache()
    root.mkdir(parents=True, exist_ok=True)
    for name in _required(profiles):
        if _complete(root, name):
            continue
        with tempfile.TemporaryDirectory(dir=root) as directory:
            stage = Path(directory)
            files = _unpack(name, stage)
            for relative in files:
                target = root / 'styles' / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                (stage / relative).replace(target)
            marker = stage / (name + '.json')
            marker.write_text(json.dumps(files), encoding='utf-8')
            marker.replace(root / marker.name)
    return root / 'styles'
