<p align="center"><img src="docs/portal/assets/hermod.jpeg" alt="Hermod logo" width="96" height="96"></p>

# Hermod Organization Norms

[English](README.md) · [中文](README.zh.md) · [Français](README.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Pre-release: Hermod 0.1.0 is published on npm (`dsh-hermod@0.1.0` plus seven plugin packages); the beta can still install from local tarballs.

This repository holds cross-repository engineering norms, Issue/PR templates, CI templates, documentation tooling and the cold-start beta portal.

## Architecture at a glance

[![Hermod closed loop](docs/diagrams/global-loop.en.svg)](docs/diagrams/global-loop.en.svg)

*Six deterministic gates turn a proposal into tested electronics, mechanics and firmware, with local auditable evidence.*

[![Hermod runtime architecture](docs/diagrams/runtime-architecture.en.svg)](docs/diagrams/runtime-architecture.en.svg)

*Canvas, Heimdall, Python executors and the local knowledge flywheel — connected through authenticated JSON-RPC.*

## Cold-start beta portal

- [Organization home](profile/README.md) (GitHub Organization profile)
- [Portal (MkDocs)](docs/index.md): M26 interface-tour GIF with the earlier six-stage recording, closed loop, repository map, cold-start toolkit, status and limitations — published at <https://hermod-engine.github.io/.github/>
- [Local installation guide](docs/onboarding-local.md): version anchors, tarballs, `install-beta`, doctor, sample project
- [Cold-start checklist](docs/cold-start-checklist.md): item-by-item acceptance of installation → canvas → gates → drawings → debugging → diagnostics
- [Status and known limitations](docs/status.md): milestones, test counts, real DSH validation and boundaries
- [Beta feedback template](ISSUE_TEMPLATE/beta-feedback.yml): requires doctor JSON, diagnostics bundle and reproduction steps
- `.github/workflows/pages.yml`: builds the MkDocs site from `mkdocs.yml` and publishes it as the organization portal at <https://hermod-engine.github.io/.github/>

## Repository map

| Repository | Responsibility | Current status |
|---|---|---|
| `dsh-hermod` | Product Bundle entry; doctor / install-beta / sample / acceptance cold-start scripts and sample project | M23 complete |
| `dsh-hermod-heimdall` | Orchestration, gates, CCS canvas state machine, cross-domain consistency, BOM/alternates, post-upgrade selection review, firmware gates, diagnostics bundle, SQLite persistence and realtime sync | M23 complete |
| `dsh-hermod-thor` | Electrical executor (schematic/PCB/BOM/netlist, STEP, ERC/DRC, manufacturing package/DFM, DC analysis, `hermodElectrical` service) | M21 complete |
| `dsh-hermod-magni` | Mechanical executor (AABB, BRep, STEP mesh, FEA/thermal, tolerance, drawings, `hermodMechanical` service) | M21 complete |
| `dsh-hermod-brokkr` | Firmware executor (PlatformIO probe and `pio run` build evidence, `hermodFirmware` service) | M22 complete |
| `dsh-hermod-mimir` | Knowledge tiering, structured search, S/A recommendations, B→P→A promotion, recommendation metrics, simulated supplier quotes, 20-type selection candidate pool | M22 complete |
| `dsh-hermod-kvasir` | Event reflux, B-tier traces, canvas clarification/debug/firmware traces | M22 complete |
| `dsh-hermod-canvas` | DSH Web engineering drawing canvas (evidence↔geometry location, selection/BOM/quotes, cross-domain decisions, drawings, debugging, selection review, diagnostics bundle, knowledge panel) | M23 complete |

## Workspace discipline

1. The root directory (multi-repo workspace) must not contain `package.json` or `node_modules`.
2. All `pnpm install` / build / test commands run inside the sub-repository directory.
3. Sub-repositories communicate only through `package.json` dependencies or Cordis events; do not import source across repositories.
4. DSH platform packages use versions strictly paired with the target `dsh`; Hermod's own packages use explicit version ranges and must not use `latest`.

## Cross-plugin event contract

Event payloads are pure JSON; publishers and consumers each declare their own structure and do not share source:

| Event | Publisher | Consumer | Key fields |
|---|---|---|---|
| `hermod/canvas-event` | Heimdall | Kvasir | `action`, `summary`, `canvas` |
| `hermod/executor-result` | Thor / Magni | Kvasir | `executor`, `tool`, `passed`, `errors`, `evidence` |

Service contract:

| Service | Provider | Consumer | Methods |
|---|---|---|---|
| `hermodKnowledge` | Mimir | Heimdall | `recommend({stage, field, options})` |
| `hermodCanvas` | Heimdall | same process / Web UI | `list` / `get` / `workspace` / `diagnostics` / `open` / `revise` / `answer` / `gate` / `mesh` / `schematic` / `drawings.*` / `selection.*` / `bom.*` / `debug.*` / `firmware.check` (authenticated route `/hermod`) |
| `hermodElectrical` | Thor | Heimdall | `runErc` / `runDrc` / `exportStep` / `exportBom` / `exportNetlist` / `lintBom` |
| `hermodMechanical` | Magni | Heimdall | `geometryCheck` / `interferenceCheck` / `feaCheck` / `thermalCheck` / `exportMesh` |

Mimir only recommends using curated S/A knowledge and promotion entries **approved by humans as A**; Kvasir's level-B traces are only for read-only retrieval and promotion scanning, and results must be marked `promotionRequired=true`. Search supports deterministic filtering by `stage` / `field` / `code` / `executor` / `tool`. B → P is decided by deterministic thresholds (occurrence count + number of distinct days) and yields low/medium/high evidence strength; P → A/Rejected requires human review; **level P can never be recommended**.

Unified executor evidence:

```json
{
  "passed": false,
  "tool": "thor_lint_bom",
  "library_version": "hermod-thor-bom-lint@0.1.0",
  "evidence": [{ "kind": "ruleset", "detail": "..." }],
  "errors": [{ "code": "MISSING_MPN", "message": "...", "refDes": "R1" }],
  "details": {}
}
```

## Commit message conventions

- Use English Conventional Commits: `feat:`, `fix:`, `docs:`, `test:`, `chore:`, `refactor:`.
- The subject line is at most 72 characters, imperative mood.
- The body explains the motivation, contract changes and how it was validated.
- When multiple repositories are involved, commit each repository separately; do not mix unrelated changes.
- Unless the user explicitly requests it, do not run `git commit` / `git push` automatically.

Example:

```text
feat(heimdall): add stage gate and CCS canvas state machine

Add the hermod_advance_stage tool with DSH-native schemas, canvas
lifecycle transitions, decision nodes, and risk hotspots.

Refs: Milestone 1
```

## Documentation sync

Before the end of each milestone, synchronize:

- the `README.md` of affected repositories;
- contract descriptions in the workspace `CLAUDE.md` that are outdated or conflict with platform facts;
- the downstream checklist for cross-repository contract changes (Thor/Magni/Mimir/Kvasir).

Architecture SVGs are reproducible: `scripts/diagrams/generate.py` regenerates all 30
diagrams, and `scripts/check-docs.py` validates the trilingual structure and relative
links from the workspace root. See `scripts/README.md`.

## Gates and validation

- An LLM's natural-language conclusion is not grounds for passing.
- Executors must return `{ passed, evidence, library_version, errors }`.
- Every new tool or decision node must come with a minimal runnable test.
- Every milestone requires at least one real DSH startup validation proving the plugin can be loaded by the official Harness; M3 additionally requires one cross-plugin event chain validation.

## Cold-start data boundaries

- All canvases, contracts, debug records, metrics and knowledge files are stored on the tester's local machine under `$DSH_HOME`.
- Metrics are written to `hermod-metrics.jsonl` (5 MB rotation); the canvas refreshes `.bak` before each persistence.
- The diagnostics bundle is generated locally by the browser; Hermod does not upload it. Testers must review and redact it themselves before sharing.
- The candidate pool is local seed data; stock/prices are not synced with real-time supplier APIs, so manual verification is required before binding.

## Packaging and CI

Every code repository reuses the same gate set in `.github/workflows/ci.yml`:

| Repository type | Steps |
|---|---|
| Plugin repositories (Heimdall / Thor / Magni / Mimir / Kvasir) | `pnpm install --frozen-lockfile` → `typecheck` → `test` → `build` → `npm pack` → upload `.tgz` |
| Bundle repository (`dsh-hermod`) | `npm run validate` → `npm pack` → upload `.tgz` |

- Runtime: Ubuntu + Node.js 24 (≥24.9) + pnpm 9; tests involving KiCad / CadQuery are skipped automatically when the toolchain is missing, while deterministic unit tests still run.
- Each workflow first performs a deterministic artifact check: the presence of `.DS_Store` or `node_modules/` in `git ls-files` fails the run, upholding workspace discipline.
- The release gate accepts only deterministic rules: the Bundle's `validate-bundle.mjs` validates patch mounts, dependency version ranges and `files[]` contents, and forbids `latest` / `*` / `workspace:`.
- Each plugin's `prepack` runs `pnpm build` first, so packaged artifacts always contain the latest `lib/`; Thor/Magni's `scripts/` and Mimir's `knowledge/` ship with the package.
- Organization-level reusable templates: `workflow-templates/dsh-plugin-ci.yml` and `workflow-templates/dsh-bundle-ci.yml` (with the corresponding `.properties.json`).
- Before release, an installed-state validation is mandatory: `npm pack` → `dsh plugin add` into a fresh profile → start with the Bundle's `cordis.patch.yml` and exercise ERC/DRC, BOM, netlist and STEP geometry; CI only covers packaging, so registry resolution must be confirmed separately in the release process.
