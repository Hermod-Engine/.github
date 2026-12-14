<p align="center"><img src="assets/hermod.jpeg" alt="Hermod logo" width="96" height="96"></p>

# Hermod

[English](README.md) · [中文](README.zh.md) · [Français](README.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Pre-release: Hermod 0.1.0 is published on npm (`dsh-hermod@0.1.0` plus seven plugin packages); the beta can still install from local tarballs.

**An end-to-end design Copilot for mechatronic products.** Built on DSH (DeepSeek Harness), it turns "proposal → component selection → electrical design → mechanical design → cross-domain validation → debug reflux" into a closed loop with deterministic gates.

```text
Proposal ──► Selection ──► Electrical design ──► Mechanical design ──► Cross-domain check ──► Debug reflux
   │            │               │                     │                       │                   │
   └────────────┴───────────────┴── Heimdall gate ────┴───────────────────────┴───────────────────┘
                                Thor / Magni executors
                                Mimir knowledge flywheel ◄── Kvasir traces
```

## Architecture at a glance

[![Hermod closed loop](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/global-loop.en.svg)](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/global-loop.en.svg)

*Six deterministic gates turn a proposal into tested electronics, mechanics and firmware, with local auditable evidence.*

[![Hermod runtime architecture](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/runtime-architecture.en.svg)](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/runtime-architecture.en.svg)

*Canvas, Heimdall, Python executors and the local knowledge flywheel — connected through authenticated JSON-RPC.*

## Why Hermod

- **Gate-first**: An LLM saying "done" doesn't count; ERC, DRC, STEP geometry, FEA/thermal and BOM completeness all return structured evidence from the executors.
- **Cross-domain closure**: Electrical drawings and mechanical assemblies share the same canvas contract, so interference, pins, nets and evidence can locate each other.
- **Knowledge flywheel**: Kvasir only writes level-B traces; Mimir promotes using deterministic thresholds, and entries enter recommendations only after human approval as A; level P is never recommended.
- **Canvas as source of truth**: Decisions, risk hotspots, component selections, drawings and debugging all attach to the same engineering drawing, and every write goes through a revision CAS.

## Repositories

| Repository | Responsibility |
|---|---|
| [dsh-hermod](https://github.com/Hermod-Engine/dsh-hermod) | Product Bundle entry, install/self-check/sample scripts |
| [dsh-hermod-heimdall](https://github.com/Hermod-Engine/dsh-hermod-heimdall) | Design stage state machine, gates, CCS decisions and canvas services |
| [dsh-hermod-thor](https://github.com/Hermod-Engine/dsh-hermod-thor) | Electrical executor: KiCad schematic/PCB, ERC/DRC, BOM, netlist, STEP |
| [dsh-hermod-magni](https://github.com/Hermod-Engine/dsh-hermod-magni) | Mechanical executor: CadQuery/OCP geometry, interference, mesh, FEA/thermal, mechanical drawings |
| [dsh-hermod-brokkr](https://github.com/Hermod-Engine/dsh-hermod-brokkr) | Firmware executor: PlatformIO probe and `pio run` build evidence |
| [dsh-hermod-mimir](https://github.com/Hermod-Engine/dsh-hermod-mimir) | Knowledge tiering, S/A recommendations, B → P → A promotion gates, candidate pool |
| [dsh-hermod-kvasir](https://github.com/Hermod-Engine/dsh-hermod-kvasir) | Debug reflux and trace compression (symptom → root cause → countermeasure) |
| [dsh-hermod-canvas](https://github.com/Hermod-Engine/dsh-hermod-canvas) | DSH Web engineering drawing canvas and evidence/geometry linking |
| [.github](https://github.com/Hermod-Engine/.github) | Organization norms, CI templates, portal and beta guides |

## Cold-start beta

Currently in the **M24 internal beta** (everyone runs their own local DSH profile; data stays local).

- [Beta portal](https://hermod-engine.github.io/.github/) ([source](https://github.com/Hermod-Engine/.github/blob/main/docs/index.md)) · [Local installation guide](https://github.com/Hermod-Engine/.github/blob/main/docs/onboarding-local.md) · [Cold-start checklist](https://github.com/Hermod-Engine/.github/blob/main/docs/cold-start-checklist.md) · [Status and known limitations](https://github.com/Hermod-Engine/.github/blob/main/docs/status.md)
- Pre-check: `node scripts/doctor.mjs` (Node, DSH, KiCad, CadQuery, DSH_HOME, canvas storage, disk)
- Sample: `node scripts/sample.mjs` generates a Hello Hermod project that passes electrical/mechanical/firmware checks
- Diagnostics: the "Diagnostics bundle" at the top of the canvas exports a local JSON; attach it when giving feedback
- Feedback: [Submit beta feedback](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml)

**Version anchors**: DSH `0.2.2-rc.5` · Node 24 (≥24.9) · KiCad `10.0.8` · CadQuery `2.8` · pnpm 9.

## Engineering discipline

- LLM conclusions are not grounds for passing; executors must return `{ passed, evidence, library_version, errors }`.
- Node only handles the DSH plugin lifecycle and I/O; all heavy computation lives in Python `scripts/`.
- Subprocesses are managed by `ctx.effect()`; when an external tool is missing, return a structured error and never fabricate evidence.
- Cross-repository communication happens only through versioned dependencies and Cordis services/events; never import source across repositories.
