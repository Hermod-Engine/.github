# Documentation tooling

These scripts keep the trilingual documentation and its diagrams reproducible. They are
developer tooling, not part of any npm package.

## Regenerate the architecture diagrams

`diagrams/generate.py` emits the ten diagram topics in English, Chinese and French
(30 editable SVGs). It writes organization diagrams to
`.github/docs/diagrams/` and executor diagrams to each repository's
`docs/diagrams/` directory.

```bash
# From the .github repository; --root defaults to the workspace that contains it.
python3 scripts/diagrams/generate.py

# Explicit workspace root, useful from a multi-repo checkout.
python3 scripts/diagrams/generate.py --root /path/to/Hermod
```

The SVGs are the checked-in artifacts and remain editable in Illustrator, Figma,
Inkscape or draw.io. Do not commit PNG renders or Chrome profiles.

| Diagram stem | Owner | Output directory |
|---|---|---|
| `global-loop`, `runtime-architecture` | organization | `.github/docs/diagrams/` |
| `bundle-assembly` | Bundle | `dsh-hermod/docs/diagrams/` |
| `gate-flow` | Heimdall | `dsh-hermod-heimdall/docs/diagrams/` |
| `electrical-pipeline` | Thor | `dsh-hermod-thor/docs/diagrams/` |
| `mechanical-pipeline` | Magni | `dsh-hermod-magni/docs/diagrams/` |
| `firmware-pipeline` | Brokkr | `dsh-hermod-brokkr/docs/diagrams/` |
| `knowledge-flywheel` | Mimir | `dsh-hermod-mimir/docs/diagrams/` |
| `reflux-flow` | Kvasir | `dsh-hermod-kvasir/docs/diagrams/` |
| `workspace-flow` | Canvas | `dsh-hermod-canvas/docs/diagrams/` |

## Check translations and links

`check-docs.py` validates the English-primary trilingual convention (language bars,
logo, sibling files), the MkDocs portal configuration and trilingual home pages,
demo media, the Pages workflow, diagram references, every relative link in
authored Markdown/HTML, full error-code coverage in `docs/errors.{md,zh,fr}.md`
against codes emitted by plugin sources, matching test counts across the status
pages and portal home pages, JSON code-fence syntax, requirement example fields,
script paths referenced in docs, MkDocs navigation coverage and zh/fr nav
translations, and relative HTML resource references. Run it from a checkout holding all nine repositories:

```bash
# From .github; the default root is the containing workspace.
python3 scripts/check-docs.py

# Or point at another multi-repo checkout.
python3 scripts/check-docs.py --root /path/to/Hermod
```

Both scripts require Python 3.9+ and only use the standard library.

## Regenerate the tool and RPC reference

`generate_reference.py` extracts `defineTool` definitions from every plugin's
`src/tools.ts` and `dispatchCanvas` switch cases from Heimdall, then writes
`.github/docs/reference/tools.{md,zh,fr.md}` and `rpc.{md,zh,fr.md}`. Tool
descriptions stay in their source language (English); page chrome is localized.
`check-docs.py` runs `--check` so stale reference pages fail the docs gate.

```bash
# From .github; the default root is the containing workspace.
python3 scripts/generate_reference.py

# Fail when the checked-in reference pages differ from source.
python3 scripts/generate_reference.py --check
```

## Build the portal locally

The organization portal is a MkDocs Material site (`mkdocs.yml`). `mkdocs-static-i18n`
builds the English pages at the root and the Chinese/French pages under `/zh/` and
`/fr/`; `hooks/i18n_links.py` rewrites cross-language links and inline media so the
same Markdown files keep working on GitHub. `docs/portal/assets/` holds the logo,
the M26 interface-tour GIF, the preserved M25 six-stage recording, the current UI screenshots and the earlier key frames.

```bash
# From .github (Python 3.12 recommended).
python3 -m venv .venv-docs
.venv-docs/bin/pip install -r requirements-docs.txt
.venv-docs/bin/mkdocs serve
```

`.github/workflows/pages.yml` builds the site and deploys it to GitHub Pages on
every push to `docs/`, `mkdocs.yml`, `hooks/` or the workflow itself. Enable Pages
in the repository settings with **GitHub Actions** as the source.

## Check release workflows

`check-release-workflows.mjs` verifies that all eight package repositories carry a
tag-triggered npm Trusted Publishing workflow (`release.yml`) with `id-token: write`,
a pinned npm >= 11.5.1, `--access public`, matching `repository.url`, and no npm
token or `registry-url` configuration.

```bash
# From .github; the default root is the containing workspace.
node scripts/check-release-workflows.mjs

# Or point at another multi-repo checkout.
node scripts/check-release-workflows.mjs --root /path/to/Hermod
```

See `docs/releasing.md` (and its `.zh.md` / `.fr.md` siblings) for the one-time
npm Trusted Publisher setup and the tag-based release procedure.
