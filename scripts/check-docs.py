#!/usr/bin/env python3
"""Trilingual consistency and relative-link checks for Hermod (English primary)."""
import argparse
import pathlib
import re
import sys
import json
import urllib.parse

parser = argparse.ArgumentParser(
    description='Check trilingual README/docs conventions and relative links across the workspace.'
)
parser.add_argument(
    '--root',
    type=pathlib.Path,
    default=pathlib.Path(__file__).resolve().parents[2],
    help='Multi-repo workspace root (default: the repository that contains .github)',
)
ROOT = parser.parse_args().root.resolve()
REPOS = [
    'dsh-hermod',
    'dsh-hermod-heimdall',
    'dsh-hermod-thor',
    'dsh-hermod-magni',
    'dsh-hermod-brokkr',
    'dsh-hermod-mimir',
    'dsh-hermod-kvasir',
    'dsh-hermod-canvas',
]
errors = []


def require(condition, message):
    if not condition:
        errors.append(message)


readme_bar = '[English](README.md) · [中文](README.zh.md) · [Français](README.fr.md)'
for repo in REPOS:
    for name in ('README.md', 'README.zh.md', 'README.fr.md'):
        path = ROOT / repo / name
        require(path.exists(), f'{repo}: missing {name}')
        if not path.exists():
            continue
        text = path.read_text()
        require(readme_bar in text, f'{repo}/{name}: missing language bar')
        require(len(text.strip().splitlines()) >= 5, f'{repo}/{name}: suspiciously short')
        require('docs/portal/assets/hermod.jpeg' in text, f'{repo}/{name}: missing logo')
    zh_path = ROOT / repo / 'README.zh.md'
    en_path = ROOT / repo / 'README.md'
    fr_path = ROOT / repo / 'README.fr.md'
    if zh_path.exists() and en_path.exists() and fr_path.exists():
        zh = zh_path.read_text()
        en = en_path.read_text()
        fr = fr_path.read_text()
        require(en != zh, f'{repo}: README.md still identical to README.zh.md')
        require(fr != zh, f'{repo}: README.fr.md identical to README.zh.md')
        require(en != fr, f'{repo}: EN and FR translations identical')


def localized_trio(directory: pathlib.Path, stem: str):
    zh = directory / f'{stem}.zh.md'
    en = directory / f'{stem}.md'
    fr = directory / f'{stem}.fr.md'
    expected = (
        f'[English]({stem}.md) · [中文]({stem}.zh.md) · '
        f'[Français]({stem}.fr.md)'
    )
    for path in (en, zh, fr):
        require(path.exists(), f'missing {path.relative_to(ROOT)}')
        if path.exists():
            require(expected in path.read_text(), f'{path.name}: missing language bar')


docs = ROOT / '.github' / 'docs'
for stem in ('onboarding-local', 'cold-start-checklist', 'how-it-works', 'status', 'errors', 'faq', 'troubleshooting', 'changelog', 'glossary', 'contributing'):
    localized_trio(docs, stem)
for stem in (
    'quickstart-10-minutes',
    'environment-sensor-node',
    'usb-sensor-device',
    'manufacturing-handoff',
):
    localized_trio(docs / 'guides', stem)
for stem in ('tools', 'rpc'):
    localized_trio(docs / 'reference', stem)
localized_trio(docs / 'adr', '0001-shared-canvas-sqlite')

# Auto-generated reference pages must match current plugin sources.
import subprocess
reference_script = pathlib.Path(__file__).resolve().with_name('generate_reference.py')
reference_run = subprocess.run(
    [sys.executable, str(reference_script), '--root', str(ROOT), '--check'],
    capture_output=True,
    text=True,
)
require(
    reference_run.returncode == 0,
    'reference docs out of date: '
    + (reference_run.stdout.strip() or reference_run.stderr.strip()),
)

org = ROOT / '.github'
for name in ('README.md', 'README.zh.md', 'README.fr.md'):
    path = org / name
    require(path.exists(), f'.github: missing {name}')
    if path.exists():
        require(readme_bar in path.read_text(), f'.github/{name}: missing language bar')

profile = org / 'profile'
for name in ('README.md', 'README.zh.md', 'README.fr.md'):
    path = profile / name
    require(path.exists(), f'.github/profile: missing {name}')
    if path.exists():
        require(readme_bar in path.read_text(), f'profile/{name}: missing language bar')
        require('assets/hermod.jpeg' in path.read_text(), f'profile/{name}: missing logo')

site_config = org / 'mkdocs.yml'
require(site_config.exists(), 'missing mkdocs.yml')
if site_config.exists():
    text = site_config.read_text()
    require('docs_structure: suffix' in text, 'mkdocs.yml: i18n suffix structure missing')
    require('hooks/i18n_links.py' in text, 'mkdocs.yml: i18n link hook not configured')
    require('portal/assets/hermod.jpeg' in text, 'mkdocs.yml: logo missing')
requirements = org / 'requirements-docs.txt'
require(requirements.exists(), 'missing requirements-docs.txt')
if requirements.exists():
    require('mkdocs-static-i18n' in requirements.read_text(), 'requirements-docs.txt: i18n plugin missing')
for name in ('index.md', 'index.zh.md', 'index.fr.md'):
    path = docs / name
    require(path.exists(), f'portal: missing {name}')
    if path.exists():
        text = path.read_text()
        require('portal/assets/hermod.jpeg' in text, f'{name}: logo missing')
        require('portal/assets/hermod-flow.mp4' in text, f'{name}: demo video missing')
        for other in ('index.md', 'index.zh.md', 'index.fr.md'):
            require(other in text, f'{name}: missing language bar link {other}')
# MkDocs navigation must point at existing pages, cover every English page and
# provide zh/fr translations for every title.
nav_titles = []
nav_targets = []
nav_section = None
for line in site_config.read_text().splitlines():
    if line.startswith('nav:'):
        nav_section = 'nav'
        continue
    if nav_section == 'nav' and line and not line[0].isspace():
        nav_section = None
    if nav_section != 'nav':
        continue
    leaf = re.match(r'\s+- ([^:]+):\s+(\S+\.md)\s*$', line)
    if leaf:
        title, target = leaf.group(1).strip(), leaf.group(2).strip()
        nav_titles.append(title)
        nav_targets.append(target)
        require((docs / target).exists(), f'mkdocs nav target missing: {target}')
        continue
    group = re.match(r'\s*- ([^:]+):\s*$', line)
    if group:
        nav_titles.append(group.group(1).strip())
authored_pages = sorted(
    path.relative_to(docs).as_posix()
    for path in docs.rglob('*.md')
    if not path.name.endswith(('.zh.md', '.fr.md'))
    and not path.name.startswith('README')
)
not_in_nav = [page for page in authored_pages if page not in nav_targets]
require(not not_in_nav, f'docs pages missing from mkdocs nav: {", ".join(not_in_nav[:8])}')
for locale, marker in (('zh', 'locale: zh'), ('fr', 'locale: fr')):
    locale_start = site_config.read_text().find(marker)
    require(locale_start != -1, f'mkdocs.yml: missing {locale} locale')
    if locale_start == -1:
        continue
    trans_start = site_config.read_text().find('nav_translations:', locale_start)
    require(trans_start != -1, f'mkdocs.yml: missing {locale} nav_translations')
    if trans_start == -1:
        continue
    keys = set()
    base_indent = None
    for line in site_config.read_text()[trans_start:].splitlines()[1:]:
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip())
        if base_indent is None:
            base_indent = indent
        if indent < base_indent:
            break
        match = re.match(r'\s+([^:]+):\s*(.*)$', line)
        if match:
            keys.add(match.group(1).strip())
    missing_titles = [title for title in nav_titles if title not in keys]
    require(
        not missing_titles,
        f'{locale} nav_translations missing: ' + ', '.join(missing_titles[:8]),
    )

workflow = org / '.github' / 'workflows' / 'pages.yml'
require(workflow.exists(), 'missing .github/workflows/pages.yml')
if workflow.exists():
    text = workflow.read_text()
    require('mkdocs build' in text, 'pages workflow: mkdocs build step missing')
    require('requirements-docs.txt' in text, 'pages workflow: requirements install missing')

# Every repository README embeds its language-specific diagram and the file exists.
DIAGRAMS = {
    'dsh-hermod': 'bundle-assembly',
    'dsh-hermod-heimdall': 'gate-flow',
    'dsh-hermod-thor': 'electrical-pipeline',
    'dsh-hermod-magni': 'mechanical-pipeline',
    'dsh-hermod-brokkr': 'firmware-pipeline',
    'dsh-hermod-mimir': 'knowledge-flywheel',
    'dsh-hermod-kvasir': 'reflux-flow',
    'dsh-hermod-canvas': 'workspace-flow',
}
READMES = {'en': 'README.md', 'zh': 'README.zh.md', 'fr': 'README.fr.md'}
for repo, stem in DIAGRAMS.items():
    for lang, name in READMES.items():
        svg = ROOT / repo / 'docs' / 'diagrams' / f'{stem}.{lang}.svg'
        require(svg.exists(), f'{repo}: missing diagram {svg.name}')
        readme = ROOT / repo / name
        if readme.exists():
            require(
                f'docs/diagrams/{stem}.{lang}.svg' in readme.read_text(),
                f'{repo}/{name}: diagram {stem}.{lang}.svg not referenced',
            )
for name, lang in (('README.md', 'en'), ('README.zh.md', 'zh'), ('README.fr.md', 'fr')):
    text = (org / name).read_text()
    for stem in ('global-loop', 'runtime-architecture'):
        require(
            f'docs/diagrams/{stem}.{lang}.svg' in text,
            f'.github/{name}: missing {stem} diagram',
        )
        require(
            (docs / 'diagrams' / f'{stem}.{lang}.svg').exists(),
            f'missing portal diagram {stem}.{lang}.svg',
        )
        profile_text = (profile / name).read_text()
        require(
            f'diagrams/{stem}.{lang}.svg' in profile_text,
            f'profile/{name}: missing {stem} diagram',
        )

# Error catalog coverage: every emitted error code is documented in all three
# languages, and each language lists the same code set.
ERR_TS_PATTERNS = (
    re.compile(r"code:\s*'([A-Z][A-Z0-9_]+)'"),
    re.compile(r"CanvasError\(\s*'([A-Z][A-Z0-9_]+)'"),
)
ERR_PY_PATTERNS = (
    re.compile(r'fail\(\s*"([A-Z][A-Z0-9_]+)"'),
    re.compile(r'"code":\s*"([A-Z][A-Z0-9_]+)"'),
)
# Informational DFM check ids are not emitted error codes.
ERR_INFO_CODES = {'EDGE_CUTS', 'PANEL_FIT', 'IMPEDANCE'}
emitted_codes = set()
for repo in REPOS:
    for sub in ('src', 'scripts'):
        directory = ROOT / repo / sub
        if not directory.exists():
            continue
        for path in directory.rglob('*'):
            if 'node_modules' in path.parts:
                continue
            if path.suffix in ('.ts', '.tsx'):
                text = path.read_text(errors='ignore')
                for pattern in ERR_TS_PATTERNS:
                    emitted_codes.update(pattern.findall(text))
            elif path.suffix in ('.py', '.mjs'):
                text = path.read_text(errors='ignore')
                for pattern in ERR_PY_PATTERNS:
                    emitted_codes.update(pattern.findall(text))
emitted_codes -= ERR_INFO_CODES
catalog_langs = {}
for lang, name in (('en', 'errors.md'), ('zh', 'errors.zh.md'), ('fr', 'errors.fr.md')):
    path = docs / name
    required = path.exists()
    require(required, f'errors catalog missing {name}')
    if required:
        catalog_langs[lang] = set(re.findall(r'`([A-Z][A-Z0-9_]+)`', path.read_text()))
if 'en' in catalog_langs:
    missing_codes = sorted(emitted_codes - catalog_langs['en'])
    require(
        not missing_codes,
        f'errors.md missing {len(missing_codes)} emitted codes: ' + ', '.join(missing_codes[:15]),
    )
    for lang in ('zh', 'fr'):
        if lang in catalog_langs:
            missing_lang = sorted(catalog_langs['en'] - catalog_langs[lang])
            extra_lang = sorted(catalog_langs[lang] - catalog_langs['en'])
            require(
                not missing_lang and not extra_lang,
                f'errors.{lang}.md code set differs from errors.md '
                f'(missing: {", ".join(missing_lang[:8])}; extra: {", ".join(extra_lang[:8])})',
            )

# Test counts in status pages and portal home pages must agree across languages.
status_counts = []
for name in ('status.md', 'status.zh.md', 'status.fr.md'):
    path = docs / name
    if path.exists():
        match = re.search(r'\*\*(\d+)\*\*', path.read_text())
        require(match is not None, f'{name}: missing **N** test count')
        if match:
            status_counts.append((name, int(match.group(1))))
index_counts = []
index_pattern = re.compile(r'(\d+)\s+(?:automated checks|项自动化检查|contrôles automatisés)')
for name in ('index.md', 'index.zh.md', 'index.fr.md'):
    path = docs / name
    if path.exists():
        match = index_pattern.search(path.read_text())
        require(match is not None, f'{name}: missing test count in home summary')
        if match:
            index_counts.append((name, int(match.group(1))))
all_counts = status_counts + index_counts
if all_counts:
    expected_count = all_counts[0][1]
    mismatched = [f'{name}={count}' for name, count in all_counts if count != expected_count]
    require(
        not mismatched,
        f'test counts disagree (expected {expected_count}): ' + ', '.join(mismatched),
    )

# Relative links in all authored docs must resolve; fenced JSON snippets must
# parse and guide requirement examples must carry the expected fields; script
# paths mentioned in docs must exist in the workspace.
checked = 0
broken = []
json_blocks = 0
bad_json = []
requirement_errors = []
missing_scripts = []
script_paths = set()
for base in [ROOT / '.github' / 'scripts', *[ROOT / repo / 'scripts' for repo in REPOS]]:
    if base.exists():
        for script in base.rglob('*'):
            if script.is_file() and script.suffix in ('.mjs', '.py', '.sh'):
                script_paths.add(script.relative_to(base).as_posix())
script_ref = re.compile(r'(?:(?:node_modules/)?dsh-hermod/|\.github/)?scripts/([A-Za-z0-9_./-]+\.(?:mjs|py|sh))')
for repo in ['.github', *REPOS]:
    for path in (ROOT / repo).rglob('*'):
        if path.suffix not in ('.md', '.html'):
            continue
        if any(part in ('node_modules', '.venv', 'dist', 'build', 'site', '__pycache__') for part in path.parts):
            continue
        checked += 1
        text = path.read_text(errors='replace')
        pattern = r'\]\(([^)\s]+)' if path.suffix == '.md' else r'href="([^"]+)"'
        targets = re.findall(pattern, text)
        if path.suffix == '.md':
            targets += re.findall(r'(?:src|href)="([^"]+)"', text)
        for target in targets:
            if target.startswith(('http://', 'https://', 'mailto:', '#', 'data:')):
                continue
            target = target.split('#')[0]
            if target == '':
                continue
            dest = (path.parent / urllib.parse.unquote(target)).resolve()
            if not dest.exists():
                broken.append(f'{path.relative_to(ROOT)} -> {target}')
        if path.suffix == '.md':
            for match in re.finditer(r'```json\s*\n(.*?)```', text, re.S):
                json_blocks += 1
                rel = path.relative_to(ROOT)
                try:
                    parsed = json.loads(match.group(1))
                except json.JSONDecodeError as exc:
                    bad_json.append(f'{rel}: {exc}')
                    continue
                if isinstance(parsed, dict) and 'requirement' in parsed:
                    requirement = parsed['requirement']
                    if not isinstance(requirement, dict):
                        requirement_errors.append(f'{rel}: requirement must be an object')
                    else:
                        for key in ('name', 'useCase', 'form', 'power', 'interfaces'):
                            value = requirement.get(key)
                            if not isinstance(value, str) or not value.strip():
                                requirement_errors.append(f'{rel}: requirement.{key} must be a non-empty string')
            for ref in script_ref.findall(text):
                if ref not in script_paths:
                    missing_scripts.append(f'{path.relative_to(ROOT)}: scripts/{ref}')
require(not broken, f'{len(broken)} broken relative links: ' + '; '.join(broken[:10]))
require(not bad_json, f'{len(bad_json)} invalid JSON snippets: ' + '; '.join(bad_json[:5]))
require(
    not requirement_errors,
    f'{len(requirement_errors)} requirement snippet problems: ' + '; '.join(requirement_errors[:5]),
)
require(
    not missing_scripts,
    f'{len(missing_scripts)} missing script references: ' + '; '.join(sorted(set(missing_scripts))[:8]),
)

if errors:
    print('FAIL')
    for message in errors:
        print('-', message)
    sys.exit(1)
print(
    f'OK: {len(REPOS)} repos, org docs and portal are trilingual; '
    f'{len(emitted_codes)} emitted error codes documented in 3 languages; '
    f'{json_blocks} JSON snippets valid; {checked} docs have only resolvable '
    'relative links and existing script references'
)
