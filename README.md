<p align="center"><img src="docs/portal/assets/hermod.jpeg" alt="Hermod logo" width="96" height="96"></p>

# Hermod — from product idea to checked design

[English](README.md) · [中文](README.zh.md) · [Français](README.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Pre-release: `dsh-hermod@0.1.0` and its seven plugins are on npm; the latest pre-release build can also be installed from local tarballs.

Hermod is a mechatronic product design Copilot that runs inside DeepSeek Harness (DSH). Describe a product, and Hermod turns the idea into a design specification, real KiCad schematics and boards, STEP models and enclosures, and PlatformIO firmware — checking each step with deterministic tools and explaining what still needs a decision.

## What you can do

- **Turn a requirement into real artifacts.** Enter the product need; Hermod compiles a design specification, then generates schematic, PCB, STEP, enclosure and firmware files into a local workspace.
- **Catch problems before they reach hardware.** Real ERC/DRC, B-rep interference and enclosure checks, power-budget, DC drop, tolerance, thermal and FEA checks return structured evidence with file paths and error codes.
- **See the whole design at a glance.** A single engineering-drawing workspace shows product, domains, functional cards and deliverables on one canvas, with decisions, risks, evidence and next actions attached to the nodes they concern.
- **Let the design ask for missing information.** Missing or conflicting fields become decision cards with options, recommended choices and a free-text escape hatch; decisions are recorded as you go.
- **Take it toward manufacturing.** BOM aggregation and completeness checks, component constraints, alternates, simulated supplier quotes, Gerber/drill/position packages, DFM pre-checks and a simulated board-house order flow.
- **Debug and improve.** Record a symptom, narrow it to affected cards, collect measured evidence and turn confirmed findings into upgrade proposals and selection reviews — locally, with a promotion gate before anything becomes reusable knowledge.

## Architecture at a glance

[![Hermod closed loop](docs/diagrams/global-loop.en.svg)](docs/diagrams/global-loop.en.svg)

*Six deterministic checkpoints move a proposal through electronics, mechanics, firmware and cross-domain checks with local, auditable evidence.*

[![Hermod runtime architecture](docs/diagrams/runtime-architecture.en.svg)](docs/diagrams/runtime-architecture.en.svg)

*The canvas, orchestration, Python executors and local knowledge flywheel, connected through authenticated JSON-RPC and live canvas updates.*

## Start here

- [Documentation portal](docs/index.md) — interface tour, screenshots, demo recording and product overview
- [Local installation guide](docs/onboarding-local.md) — tool prerequisites, npm or tarball install, first design walkthrough, troubleshooting
- [Cold-start checklist](docs/cold-start-checklist.md) — a concrete acceptance run from install to diagnostics
- [Status and limits](docs/status.md) — what is verified, what is simulated, and what is still out of scope
- [Beta feedback](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml) — attach `doctor --json` and the diagnostics bundle
- [Organization profile](profile/README.md) — the short public overview of Hermod

## Repositories

| Repository | What it provides |
|---|---|
| [dsh-hermod](https://github.com/Hermod-Engine/dsh-hermod) | The installable bundle, plus preflight (`doctor`), installer, sample project and acceptance scripts |
| [dsh-hermod-heimdall](https://github.com/Hermod-Engine/dsh-hermod-heimdall) | Design workflow orchestration, checkpoints, decision cards, workspace projection, persistence and live sync |
| [dsh-hermod-thor](https://github.com/Hermod-Engine/dsh-hermod-thor) | Electrical executor: schematic and PCB generation, ERC/DRC, BOM, netlist, STEP, manufacturing and DC analysis |
| [dsh-hermod-magni](https://github.com/Hermod-Engine/dsh-hermod-magni) | Mechanical executor: B-rep geometry and interference checks, enclosure generation, meshes, FEA, thermal, tolerance and drawings |
| [dsh-hermod-brokkr](https://github.com/Hermod-Engine/dsh-hermod-brokkr) | Firmware executor: PlatformIO project generation, manifest/pin checks and real builds |
| [dsh-hermod-mimir](https://github.com/Hermod-Engine/dsh-hermod-mimir) | Knowledge base: curated candidates, recommendations, trace search, promotion review and simulated supplier quotes |
| [dsh-hermod-kvasir](https://github.com/Hermod-Engine/dsh-hermod-kvasir) | Local trace capture for decisions, checkpoints, debugging and executor outcomes |
| [dsh-hermod-canvas](https://github.com/Hermod-Engine/dsh-hermod-canvas) | The web canvas: engineering-drawing workspace, selection and BOM, evidence views, drawings, debug and knowledge panels |

## Trustworthy by construction

Hermod never treats a model's statement that something is done as proof. Every check runs a real tool through a deterministic gate and returns structured evidence: `passed`, `evidence`, `library_version` and `errors`. When a required tool is missing, the result says so (`KICAD_MISSING`, `CADQUERY_MISSING`, `PIO_MISSING`) instead of fabricating a pass.

Heavy work lives in Python scripts that call KiCad, CadQuery and PlatformIO; Node handles the DSH plugin lifecycle, state and I/O. Writes to a canvas go through revision checks so concurrent sessions cannot silently overwrite each other.

## Your data stays local

Canvases, contracts, traces, metrics, generated designs and diagnostics live under `$DSH_HOME` on your machine. Hermod does not upload them. Supplier quotes, board-house orders and component data are clearly marked as simulated or manual until real adapters are configured. Review and redact the diagnostics bundle yourself before sharing it.

## Contributing and maintenance

- [Local installation guide](docs/onboarding-local.md) and the [releasing guide](docs/releasing.md) cover development and release setup.
- Architecture diagrams are reproducible from the workspace root with `python3 .github/scripts/diagrams/generate.py` and checked together with trilingual docs by `python3 .github/scripts/check-docs.py`. See [scripts/README.md](scripts/README.md).
- CI templates for plugins and the bundle live in [workflow-templates/](workflow-templates/); [docs/status.md](docs/status.md) summarizes verified behavior and boundaries.
