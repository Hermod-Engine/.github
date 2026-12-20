<p align="center"><img src="assets/hermod.jpeg" alt="Hermod logo" width="96" height="96"></p>

# Hermod

[English](README.md) · [中文](README.zh.md) · [Français](README.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Pre-release: `dsh-hermod@0.2.0` and its seven plugins are on npm.

**Hermod turns a product requirement into a checked mechatronic design inside DeepSeek Harness (DSH).** Describe what you want to build; Hermod compiles a design specification, generates real KiCad schematics and boards, STEP models and enclosures, and PlatformIO firmware, and runs deterministic checks at every step.

[![Hermod closed loop](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/global-loop.en.svg)](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/global-loop.en.svg)

[![Hermod runtime architecture](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/runtime-architecture.en.svg)](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/runtime-architecture.en.svg)

## What makes it different

- **Evidence, not promises.** ERC/DRC, B-rep geometry, enclosure checks, tolerance, thermal and FEA all return structured evidence with file paths and error codes.
- **One engineering-drawing workspace.** Product, domains, functional cards, deliverables, decisions and risks live on a single canvas with live sync and revision safety.
- **Local by default.** Canvases, traces, generated designs and diagnostics stay under `$DSH_HOME`; nothing is uploaded.

## Try it

```sh
dsh --profile hermod --from-default-profile web --dump-config
dsh plugin --profile hermod add -w dsh-hermod@0.2.0
dsh --profile hermod
```

- [Documentation portal](https://hermod-engine.github.io/.github/)
- [Install locally](https://github.com/Hermod-Engine/.github/blob/main/docs/onboarding-local.md)
- [Cold-start checklist](https://github.com/Hermod-Engine/.github/blob/main/docs/cold-start-checklist.md)
- [Status and limits](https://github.com/Hermod-Engine/.github/blob/main/docs/status.md)
- [Send beta feedback](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml)
- [Installable bundle](https://github.com/Hermod-Engine/dsh-hermod) · [Canvas](https://github.com/Hermod-Engine/dsh-hermod-canvas) · [Orchestration](https://github.com/Hermod-Engine/dsh-hermod-heimdall) · [Electrical](https://github.com/Hermod-Engine/dsh-hermod-thor) · [Mechanical](https://github.com/Hermod-Engine/dsh-hermod-magni) · [Firmware](https://github.com/Hermod-Engine/dsh-hermod-brokkr) · [Knowledge](https://github.com/Hermod-Engine/dsh-hermod-mimir) · [Traces](https://github.com/Hermod-Engine/dsh-hermod-kvasir)

**Version anchors**: DSH `0.2.2-rc.5` · Node 24 (≥24.9) · KiCad `10.0.8` · CadQuery `2.8` · PlatformIO 6.x (optional) · pnpm 9.
