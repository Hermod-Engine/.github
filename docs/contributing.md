# Contributing

[English](contributing.md) · [中文](contributing.zh.md) · [Français](contributing.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

This guide covers the day-to-day contributor workflow for the Hermod workspace: local setup, architecture rules, adding a tool or contract field, tests, trilingual docs and commit/release conventions. By contributing you agree that changes stay Apache-2.0 licensed.

## Workspace layout

Use one workspace directory with nine checkouts side by side. Do not create a root `package.json` or `node_modules`; every install, build and test runs inside the owning repository.

| Repository | Role | Service/tool prefix |
| --- | --- | --- |
| `dsh-hermod` | Bundle entry: patch declarations, `doctor`, `sample`, `install-beta`, `acceptance`, backup/restore scripts | — |
| `dsh-hermod-heimdall` | Orchestration: stages, gates, CCS decisions, canvas service, design spec, RPC/SSE bridge | `hermod_*` |
| `dsh-hermod-thor` | Electrical executor: KiCad generation, ERC/DRC, BOM/netlist/STEP/drawings, manufacturing, DFM, DC analysis | `thor_*` |
| `dsh-hermod-magni` | Mechanical executor: B-rep checks, enclosure, mesh, drawings, tolerance, FEA/thermal | `magni_*` |
| `dsh-hermod-brokkr` | Firmware executor: PlatformIO probe, generation and `pio run` | `brokkr_*` |
| `dsh-hermod-mimir` | Knowledge: candidate pool, recommendations, trace search, promotions, adoption stats | `mimir_*` |
| `dsh-hermod-kvasir` | Reflux: B-tier traces from canvas/executor events | `kvasir_*` |
| `dsh-hermod-canvas` | DSH Web design workspace client bundle | — |
| `.github` | Organization docs/portal, workflow templates, docs and release checkers | — |

## Local development

Requirements: Node.js ≥ 24.9.0, pnpm 9, Python 3.12+ (3.14 local is fine), optionally KiCad 10.0.8, CadQuery 2.8 venv and PlatformIO 6.x. DSH runtime is pinned to `0.2.2-rc.5` with matching `@deepseek-ai/dsh-tools@0.2.2-rc.5`.

```bash
# Inside each package repository
cd dsh-hermod-heimdall
pnpm install
pnpm typecheck
pnpm test
pnpm build

# Bundle checks
cd ../dsh-hermod
pnpm test
pnpm validate

# Documentation gate from the workspace root or .github
python3 .github/scripts/check-docs.py --root .
python3 .github/scripts/generate_reference.py --root . --check
```

Real-toolchain environment overrides: `HERMOD_PYTHON` (CadQuery Python), `KICAD_CLI_PATH`, `PLATFORMIO_PATH`. Magni tests accept `MAGNI_TEST_PYTHON`. Tests that need KiCad or CadQuery skip or report `KICAD_MISSING`/`CADQUERY_MISSING` when the toolchain is absent; never fake a pass.

## Architecture rules

1. **Language boundary** — TypeScript owns plugin lifecycle, schemas, state and I/O; all heavy computation (KiCad parsing/generation, geometry, FEA, firmware analysis) lives in Python under each executor's `scripts/` directory.
2. **Subprocess lifecycle** — external tools are invoked with `child_process.spawn` (argv arrays, no shell concatenation), managed through `ctx.effect()` and honour `exec.signal`; Python scripts emit one JSON object on stdout.
3. **Gate-first evidence** — executors return `{ passed, evidence, library_version, errors, details }`. Heimdall gates call real checks; missing services return structured errors (`evidence_unavailable`, `CANVAS_*_UNAVAILABLE`), never silent passes.
4. **DSH-native schemas** — model-visible tools use `defineTool` with native `ParameterSchemaSpec`/`ValueSchemaSpec`; plugin config uses Schemastery. Do not use Zod or `any`.
5. **Determinism** — generated files, IDs, quotes and tests must be deterministic; no timestamps in assertions (inject `now`).
6. **Local-only** — no automatic network uploads or real orders; diagnostics and backups stay local.

## Adding a model tool

1. Add/extend the TypeScript definition in the repository's `src/tools.ts` with `defineTool`, native parameter schema, output schema/render and `exec.signal` handling.
2. Put the computation in a Python script under `scripts/` (toolchain resolution from `scripts/toolchain.py` where applicable) and JSON in/out.
3. Wire the service (`src/service.ts`) and plugin registration/index so the tool count and tests remain consistent.
4. Add a vitest case that exercises success and structured failure paths (schema validation errors, missing tool, invalid input).
5. Update the repo README trio when the capability changes, regenerate reference docs (`generate_reference.py`), run `check-docs.py`, and give an English commit message.

## Changing a contract or canvas schema

If you change fields in `CanvasSnapshot`, the contract schema or design-spec output:

1. Update Heimdall's types, `parseSnapshot` persistence validation and migration/compat handling.
2. List and update every affected consumer: Thor/Magni/Brokkr executor requests, workspace projection, Canvas client types/UI, Mimir/Kvasir event/refs mappings.
3. Add regression tests for persistence round-trip, rejection of invalid entries and the new gate behavior.
4. Update [glossary](glossary.md), [error catalog](errors.md), guides and generated reference pages in all three languages.

## Documentation rules

- English is primary (`README.md`, `page.md`); Chinese is `*.zh.md`, French is `*.fr.md`. Each file starts with the language bar and the portal link.
- Keep headings, code fences and identifiers aligned across the trio; `check-docs.py` checks language bars, sibling files, links, JSON snippet syntax, requirement example fields, referenced script paths, MkDocs nav coverage and zh/fr translation keys, error-code coverage, test-count consistency, guide/troubleshooting/glossary/contributing trios and that reference pages match source.
- Regenerate diagrams with `scripts/diagrams/generate.py` and reference pages with `scripts/generate_reference.py`; do not hand-edit generated output.
- New error codes emitted by plugins must be added to `docs/errors.{md,zh,fr.md}` or the docs gate fails.

## Commit conventions

Use Conventional Commits with an imperative subject of at most 50 characters, a blank line, and a body wrapped at 72 characters explaining what and why. Put a `Co-Authored-By:` trailer when an AI assisted.

```text
feat(firmware): emit hermod-frame@1 protocol

- Define HERMOD_FRAME_PROTOCOL in hermod_board.h
- Emit one HERMOD_FRAME v1 line per tick in templates

Co-Authored-By: Claude Code <noreply@anthropic.com>
```

Types used here: `feat`, `fix`, `docs`, `test`, `ci`, `refactor`, `chore`. Do not commit secrets, `.env`, npm tokens or local `.pio`/`.venv` artifacts. Do not force-push shared branches or bypass reviews.

## Tests and CI

- Every repository runs `install → typecheck → test → build` and packs a tarball in the Ubuntu/macOS/Windows CI matrix; the Bundle additionally runs tests and `validate-bundle`.
- Real-toolchain workflows (`real-toolchain.yml`, `windows-real-toolchain.yml`) verify KiCad/CadQuery/PlatformIO and fresh-profile installation; they are manual/weekly and may require runners with those tools installed.
- For a local full regression, run the per-repo commands above plus `python3 .github/scripts/check-docs.py --root .`.

## Releasing

Release steps, Trusted Publisher setup and tag order live in [Releasing](releasing.md). Update the [changelog](changelog.md) `Unreleased` section before tagging and move entries under the new version when publishing. Release tags (`v*`) trigger OIDC publishing with provenance; no npm token is stored in the repositories.

## Questions and feedback

Open a [beta feedback issue](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml) or a discussion for design proposals. Security or privacy concerns: report privately to the organization maintainers rather than in a public issue.
