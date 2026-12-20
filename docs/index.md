[English](index.md) · [中文](index.zh.md) · [Français](index.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

<p align="center">
  <img src="portal/assets/hermod.jpeg" alt="Hermod logo" width="96" height="96">
</p>

# Hermod

**Design electronics, mechanics and firmware together — with evidence that keeps up.**

Hermod is a mechatronics design copilot for DeepSeek Harness (DSH). Describe a product requirement, generate real schematic, PCB, STEP, enclosure and firmware artifacts, and check them with real EDA, CAD and build tools before anything leaves your machine. A model saying "it's done" never counts: each checkpoint returns structured, inspectable evidence.

[Quick start — 10 minutes](guides/quickstart-10-minutes.md){ .md-button .md-button--primary }
[Install locally](onboarding-local.md){ .md-button }
[Status & limits](status.md){ .md-button }

<div class="hermod-chips">
<span>DSH <strong>0.2.2-rc.5</strong></span>
<span>Node <strong>≥ 24.9</strong></span>
<span>KiCad <strong>10.0.8</strong></span>
<span>CadQuery <strong>2.8</strong></span>
<span>Local-only <strong>data</strong></span>
<span>Pre-release <strong>0.2.0</strong></span>
</div>

Hermod is a **design copilot, not a replacement** for professional EDA/CAD review. It does not connect to live distributor or board-house APIs and never places real orders — procurement and manufacturing are clearly-marked local simulations.

## What you can do

- **Start from a requirement, not a blank file.** Describe the product in plain language. Hermod compiles it into a structured design specification: power rails, functional blocks, interfaces, enclosure envelope, firmware target and explicit gaps.
- **Generate real artifacts.** From the same specification, Hermod produces a KiCad schematic and a DRC-clean two-layer PCB sized to your enclosure, exports the board as STEP, builds a matching open-top enclosure with connector openings, and scaffolds a PlatformIO firmware project whose pin contract is checked against the schematic.
- **Check with real tools.** KiCad ERC/DRC, CadQuery B-rep containment and interference, linear FEA and thermal estimates, firmware manifests and pin mappings, and PlatformIO builds — each returns structured evidence with clear error codes.
- **Make decisions on the canvas.** Missing or conflicting information becomes a decision card with evidence, structured options, downstream impact, an optional knowledge-backed recommendation and a free-text escape hatch. Nothing important is guessed silently.
- **See how everything connects.** One engineering workspace shows product, domains, function cards and artifacts together. Click an ERC/DRC violation, an interference volume or a manufacturing issue to locate it in the schematic or 3D geometry.
- **Keep your data local.** Canvases, traces, metrics and diagnostics stay on your machine. Procurement quotes and board-house orders are clearly marked simulations; nothing is uploaded and no real order is placed.

## Take the tour

<figure class="hermod-demo" markdown>
  <a href="portal/assets/ui/workspace.webp"><img width="1440" height="900" src="portal/assets/ui/workspace.webp" alt="Hermod workspace with header, six-stage lens, engineering graph, navigator and inspector"></a>
</figure>

*One workspace for the whole product: the six-stage lens, engineering graph, next actions and inspector share the same selection.*

<div class="hermod-shots" markdown>
<figure markdown>
  <a href="portal/assets/ui/selection.webp"><img loading="lazy" width="1440" height="900" src="portal/assets/ui/selection.webp" alt="Selection constraints and candidate drawer"></a>
  <figcaption>Selection constraints and candidates</figcaption>
</figure>
<figure markdown>
  <a href="portal/assets/ui/drawing.webp"><img loading="lazy" width="1440" height="900" src="portal/assets/ui/drawing.webp" alt="Drawing generation and schematic preview"></a>
  <figcaption>Drawing generation and schematic preview</figcaption>
</figure>
</div>

[Dark mode](portal/assets/ui/dark.webp) · [390 px phone layout](portal/assets/ui/mobile.webp)

<figure class="hermod-demo" markdown>
  <video autoplay loop muted playsinline controls width="960" height="600" src="portal/assets/hermod-flow.mp4" aria-label="Hermod interface tour: workspace, selection, design generation, drawing preview, search and dark mode"></video>
</figure>

*A six-step tour of the workspace: next actions, selection constraints, design specification, drawing preview, ⌘K search and dark mode. The earlier six-stage gate recording is available as the [six-stage walkthrough](portal/assets/hermod-flow-m25.mp4).*

## One workspace, six checkpoints

| Checkpoint | What you do | What Hermod checks |
| --- | --- | --- |
| 01 Proposal | Describe the requirement and constraints; review the suggested function tree | Required fields, structured tree, open decisions |
| 02 Selection | Pick components, set hard constraints, lock the primary part, add alternates and quotes | Eligibility, locks, BOM completeness, simulated procurement risk |
| 03 Electrical | Generate or open the schematic and board; review ERC/DRC evidence | Real KiCad ERC/DRC, BOM and netlist consistency |
| 04 Mechanical | Check the STEP assembly against the enclosure and tolerances | B-rep containment and interference, tolerance stack-up, FEA/thermal estimates |
| 05 Cross-domain | Connect power and interfaces between cards | Port direction/type, voltage, protocol and power budget |
| 06 Debug | Record symptoms, confirm with measured evidence, accept upgrades | Firmware manifest and pin mapping, real PlatformIO build, reflux traces |

The canvas is the single source of truth. Every change bumps the revision; edits to an accepted or rejected proposal return it to `Draft` so decisions and design stay in sync. Missing information never hard-fails — it becomes a decision card you can answer.

## Generate a complete starter design

With a requirement such as "indoor temperature monitor, USB 5 V, I2C, 120 × 80 × 30 mm enclosure", the design tab can take you from nothing to a checked starter kit:

1. **Schematic** — power input, optional 3.3 V LDO, MCU, I2C sensors/display, pull-ups and decoupling capacitors, with an embedded-symbol KiCad file validated by real ERC.
2. **PCB** — envelope-aware placement (connector anchored at the edge, decoupling capacitors beside the MCU/regulator, bus lanes ordered by fanout) with real DRC, shown with HPWL and track-length metrics.
3. **STEP & 3D** — board STEP exported from KiCad and rendered as a real triangle mesh; switch between 3D assembly and PCB top view, locate interference and DRC positions.
4. **Enclosure** — open-top shell generated around the board with walls, floor, supports and connector openings positioned from the saved connector descriptors.
5. **Firmware** — PlatformIO project with `include/hermod_board.h`, target-specific native / ESP-IDF / Arduino templates and a pin contract cross-checked against the schematic; native projects build and run locally.

## Quick start

```sh
# 1. Check your machine (Node, DSH, KiCad, CadQuery, PlatformIO, storage)
node scripts/doctor.mjs

# 2. Create the Hello Hermod sample project
node scripts/sample.mjs --to ~/hermod-sample

# 3. Start the Hermod profile and open the canvas from the sidebar
dsh --profile hermod
```

Hermod runs as a personal local profile. See the [local installation guide](onboarding-local.md) for the npm and tarball options, version anchors and platform notes, and the [cold-start checklist](cold-start-checklist.md) for a guided first run.

## Guides and troubleshooting

- [Quick start: requirement to verified design in 10 minutes](guides/quickstart-10-minutes.md) — USB temperature sensor from requirement to six checkpoints.
- [Environmental sensor node](guides/environment-sensor-node.md) — temperature, humidity, pressure and IMU with ventilated enclosure and native frames.
- [USB sensor device](guides/usb-sensor-device.md) — CDC/HID descriptor headers, frame output and local acceptance.
- [Manufacturing package, DFM and local handoff](guides/manufacturing-handoff.md) — fabrication package, local SHA-256 manifest and simulated board house.
- [Troubleshooting](troubleshooting.md) — toolchain, generation, gate, firmware, sync and recovery fixes.

- [Changelog](changelog.md) — release notes and unreleased changes since 0.1.0.
- [Model tools reference](reference/tools.md) and [Canvas RPC reference](reference/rpc.md) — generated from plugin sources.
- [Glossary](glossary.md) and [Contributing](contributing.md) — shared terminology and contributor workflow.
## Repositories

| Repository | What it does |
| --- | --- |
| [dsh-hermod](https://github.com/Hermod-Engine/dsh-hermod) | One-package install: bundles the canvas, orchestration, executors and knowledge base; ships doctor, sample, install and acceptance tools |
| [dsh-hermod-canvas](https://github.com/Hermod-Engine/dsh-hermod-canvas) | The DSH Web design workspace: engineering graph, inspector, schematic/3D/PCB views, decisions, BOM, manufacturing and debug panels |
| [dsh-hermod-heimdall](https://github.com/Hermod-Engine/dsh-hermod-heimdall) | Orchestration: stage state machine, gate evidence, decision cards, revision-safe storage, design generation and RPC |
| [dsh-hermod-thor](https://github.com/Hermod-Engine/dsh-hermod-thor) | KiCad electrical toolchain: ERC/DRC, schematic/PCB generation, BOM, netlist, STEP, drawings, manufacturing package, DFM and DC analysis |
| [dsh-hermod-magni](https://github.com/Hermod-Engine/dsh-hermod-magni) | CadQuery mechanical toolchain: B-rep checks, enclosure generation, meshes, drawings, tolerance, FEA and thermal estimates |
| [dsh-hermod-brokkr](https://github.com/Hermod-Engine/dsh-hermod-brokkr) | PlatformIO firmware toolchain: project generation, template/header output, probe and real `pio run` builds |
| [dsh-hermod-mimir](https://github.com/Hermod-Engine/dsh-hermod-mimir) | Local component pool, knowledge recommendations, trace search, promotion review and adoption metrics |
| [dsh-hermod-kvasir](https://github.com/Hermod-Engine/dsh-hermod-kvasir) | Captures decisions, debug sessions and executor failures as local traces for review and promotion |
| [.github](https://github.com/Hermod-Engine/.github) | Documentation portal, onboarding guides, release notes and organization norms |

## Data & privacy

- Canvases, traces, metrics and diagnostic bundles are stored under your local DSH home.
- Supplier quotes, manufacturing quotes and board-house ordering are deterministic local simulations.
- Diagnostics downloads are assembled locally and are never uploaded automatically.
- Shared/team canvases can optionally use a local SQLite database with revision-safe concurrent edits.

## Status & feedback

Hermod is in pre-release. The current codebase passes a full local release regression with 450 automated checks, real KiCad/CadQuery/PlatformIO runs, and a fresh-profile end-to-end flow that generates all artifacts and passes all six checkpoints. See [Status & limits](status.md) for what is verified and what is not yet production-grade.

Can't get through your first run? Send the diagnostics bundle — [beta feedback](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml){ .md-button .md-button--primary }
