#!/usr/bin/env python3
"""Trilingual consistency and relative-link checks for Hermod (English primary)."""
import argparse
import pathlib
import re
import sys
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
for stem in ('onboarding-local', 'cold-start-checklist', 'status'):
    localized_trio(docs, stem)
localized_trio(docs / 'adr', '0001-shared-canvas-sqlite')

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
        require('portal/assets/hermod-flow.gif' in text, f'{name}: demo GIF missing')
        for other in ('index.md', 'index.zh.md', 'index.fr.md'):
            require(other in text, f'{name}: missing language bar link {other}')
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

# Relative links in all authored docs must resolve.
checked = 0
broken = []
for repo in ['.github', *REPOS]:
    for path in (ROOT / repo).rglob('*'):
        if path.suffix not in ('.md', '.html'):
            continue
        if any(part in ('node_modules', '.venv', 'dist', 'build', 'site', '__pycache__') for part in path.parts):
            continue
        checked += 1
        text = path.read_text(errors='replace')
        pattern = r'\]\(([^)\s]+)' if path.suffix == '.md' else r'href="([^"]+)"'
        for target in re.findall(pattern, text):
            if target.startswith(('http://', 'https://', 'mailto:', '#', 'data:')):
                continue
            target = target.split('#')[0]
            if target == '':
                continue
            dest = (path.parent / urllib.parse.unquote(target)).resolve()
            if not dest.exists():
                broken.append(f'{path.relative_to(ROOT)} -> {target}')
require(not broken, f'{len(broken)} broken relative links: ' + '; '.join(broken[:10]))

if errors:
    print('FAIL')
    for message in errors:
        print('-', message)
    sys.exit(1)
print(f'OK: {len(REPOS)} repos, org docs and portal are trilingual; {checked} docs have only resolvable relative links')
