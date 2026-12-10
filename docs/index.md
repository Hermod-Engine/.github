[English](index.md) · [中文](index.zh.md) · [Français](index.fr.md)

<p align="center">
  <img src="portal/assets/hermod.jpeg" alt="Hermod logo" width="96" height="96">
</p>

# Hermod

**Turn mechatronic design into a verifiable closed loop.**

From proposal and component selection through electrical and mechanical design to cross-domain validation and debug reflux — every step is guarded by deterministic gates. An LLM saying "it's done" doesn't count: ERC, DRC, STEP geometry, the firmware manifest and pin mapping must all provide structured evidence.

[Local installation guide](onboarding-local.md){ .md-button .md-button--primary }
[Cold-start checklist](cold-start-checklist.md){ .md-button }
[Status and limitations](status.md){ .md-button }

<div class="hermod-chips">
<span>DSH <strong>0.2.2-rc.5</strong></span>
<span>Node <strong>≥ 24.9</strong></span>
<span>KiCad <strong>10.0.8</strong></span>
<span>CadQuery <strong>2.8</strong></span>
<span>Local-only <strong>data</strong></span>
<span>Pre-release <strong>0.1.0</strong></span>
</div>

## Current interface (M26)

<figure class="hermod-demo" markdown>
  <a href="portal/assets/ui/workspace.png"><img src="portal/assets/ui/workspace.png" alt="Hermod M26 workspace: brand header, numbered stage lens, engineering graph, navigator and Inspector"></a>
</figure>

*The M26 precision-instrument workspace: the GitHub organization mark anchors the header, the six-stage lens is numbered, and every card, artifact, decision and risk shares one graph.*

<div class="hermod-shots" markdown>
<figure markdown>
  <a href="portal/assets/ui/selection.png"><img src="portal/assets/ui/selection.png" alt="Selection constraints and candidate drawer"></a>
  <figcaption>Selection constraints and candidate drawer</figcaption>
</figure>
<figure markdown>
  <a href="portal/assets/ui/drawing.png"><img src="portal/assets/ui/drawing.png" alt="Drawing generation and schematic preview"></a>
  <figcaption>Drawing generation and schematic preview</figcaption>
</figure>
</div>

[Dark mode](portal/assets/ui/dark.png) · [390 px phone layout](portal/assets/ui/mobile.png)

## Demo: one closed loop, six gates (M25 recording)

<figure class="hermod-demo" markdown>
  <img src="portal/assets/hermod-flow.gif" alt="Hermod six-stage demo recorded in a local DSH profile">
</figure>

*This recording predates M26 and shows the earlier interface; the screenshots above reflect the current UI.*

*Recorded on a local DSH 0.2.2-rc.5 profile with real KiCad 10.0.8 and CadQuery 2.8: proposal → sourcing → electrical → mechanical → cross-domain → debug.*

1. **Proposal** — fill the requirement form; a deterministic 17-card / 10-edge functional tree is generated.
2. **Sourcing** — a blocked gate raises CCS decision nodes; answering writes `components` and `powerBudget` back into the contract.
3. **Electrical** — `thor_run_erc` and `thor_run_drc` pass on the sample KiCad project; evidence cards expose executor and library versions.
4. **Mechanical** — `magni_geometry_check` passes BRep containment; the 3D deck renders the real STEP mesh.
5. **Cross-domain** — interface direction/type/voltage/protocol and power-budget checks pass; every passing gate auto-proposes the canvas.
6. **Debug** — the firmware manifest and pin check pass; zero unresolved decisions and zero failed checks remain.

Key frames: [requirement form](portal/assets/demo/01-requirement-form.png) · [decision nodes](portal/assets/demo/03-sourcing-gate-blocked.png) · [schematic violations](portal/assets/demo/09-schematic-view.png) · [3D STEP view](portal/assets/demo/11-geometry-view.png) · [final workspace](portal/assets/demo/07-gate-debug.png).

## One closed loop, six gates

| Stage | Gate | What must be evidenced |
| --- | --- | --- |
| 01 Proposal | Proposal gate | `title`, `useCase`, `constraints`; deterministic functional tree |
| 02 Sourcing | Sourcing / BOM | `components`, `powerBudget`, hard-constraint eligibility, locked primary selection |
| 03 Electrical | Thor ERC / DRC | ERC and DRC reports, BOM, netlist, manufacturing package, DFM pre-check |
| 04 Mechanical | Magni geometry | BRep containment, interference, tolerance, FEA / thermal confidence |
| 05 Cross-domain | Interface / power | direction, kind, voltage, protocol and power-budget consistency |
| 06 Debug | Brokkr / Kvasir | firmware manifest and pin mapping, build evidence, tier-B traces |

The canvas is the single source of truth. Every write carries a revision CAS; any change sends the canvas back to `Draft` and re-runs the gate. Missing information never hard-fails: Heimdall raises a CCS decision node with evidence, options, downstream impact and an optional Mimir recommendation.

## Quick start

```sh
# 1. Preflight this machine (Node, DSH, KiCad, CadQuery, PlatformIO, storage)
node node_modules/dsh-hermod/scripts/doctor.mjs

# 2. Generate the sample project
node node_modules/dsh-hermod/scripts/sample.mjs

# 3. Launch the beta profile
dsh --profile hermod
```

Each tester uses a personal local profile; canvases, debug traces and metrics stay on the machine and are never uploaded. See the [local installation guide](onboarding-local.md) for version anchors and the [cold-start checklist](cold-start-checklist.md) for the first-run path.

## Organization repository map

| Repository | Role |
| --- | --- |
| [dsh-hermod](https://github.com/Hermod-Engine/dsh-hermod) | Bundle entry: `cordis.patch.yml`, doctor / sample / install-beta / acceptance scripts |
| [dsh-hermod-heimdall](https://github.com/Hermod-Engine/dsh-hermod-heimdall) | Stage state machine, contract gates, CCS decisions, canvas service and persistence |
| [dsh-hermod-thor](https://github.com/Hermod-Engine/dsh-hermod-thor) | KiCad schematic / PCB, ERC / DRC, BOM, netlist, STEP and drawings |
| [dsh-hermod-magni](https://github.com/Hermod-Engine/dsh-hermod-magni) | CadQuery / OCP geometry, interference, meshes, FEA / thermal and drawings |
| [dsh-hermod-brokkr](https://github.com/Hermod-Engine/dsh-hermod-brokkr) | PlatformIO probe, `pio run` build evidence and firmware artifacts |
| [dsh-hermod-mimir](https://github.com/Hermod-Engine/dsh-hermod-mimir) | S/A recommendations, candidate pool, B → P → A promotion gates, structured search |
| [dsh-hermod-kvasir](https://github.com/Hermod-Engine/dsh-hermod-kvasir) | Compresses debug events into tier-B traces; read-only, never used for recommendations |
| [dsh-hermod-canvas](https://github.com/Hermod-Engine/dsh-hermod-canvas) | Engineering-graph canvas, evidence ↔ geometry locating, selection, BOM, drawing workflows |
| [.github](https://github.com/Hermod-Engine/.github) | Organization norms, CI templates, this portal, beta guides and feedback template |

## Status and boundaries

**Verified**

- Eight repositories, 411 deterministic tests green (macOS + Linux real-machine runs); `validate-bundle` passes.
- Real KiCad 10.0.8 and CadQuery 2.8: ERC/DRC, BOM, netlist, STEP geometry, manufacturing package, DFM, drawings and firmware builds.
- SQLite shared canvas with per-row CAS, cross-process sync and long-poll updates; JSON file backend remains the default.
- M25-A compiles structured requirements into deterministic design specifications: blocks, selection types, power rails, interfaces, mechanical envelope, firmware target, artifact plan and explicit gaps.
- M25-B materializes the spec into a real KiCad schematic through Thor, validates it with `kicad-cli sch erc`, and writes `schematicPath` back to the canvas; the product Inspector exposes the design-spec and generation flow.
- M25-C materializes the same spec into a deterministic two-layer KiCad PCB with scaffold placement and simplified routing, validates it with `kicad-cli pcb drc`, and writes `boardPath` back; the Inspector generates PCBs and the workspace derives their readiness.
- M25-D exports that board to STEP through Thor, writes an absolute `stepPath`, marks the STEP artifact ready and lets the existing mechanical gate consume it via `magni_geometry_check`; the Inspector generates STEP and shows its path and byte count.
- M25-E makes the generated PCB honor the design-spec mechanical envelope: a deterministic grid with 4 mm clearance, centered at the origin, records placement/rows/columns on `design.board`, and returns `CANVAS_BOARD_ENVELOPE_TOO_SMALL` instead of producing a board that cannot fit.
- M25-F generates a real open-top enclosure around the board STEP with CadQuery, inside the requirement envelope (2 mm walls, floor and four supports), writes the cavity into `contract.enclosure` for the existing mechanical gate, and returns `CANVAS_ENCLOSURE_ENVELOPE_TOO_SMALL` when the shell cannot fit.
- M25-G generates a deterministic PlatformIO firmware project from the design spec, validates its manifest, writes `firmwarePath`/`firmwareBuild` back to the canvas, and lets the existing Brokkr gate produce real firmware; native specs build offline (33,432 B program verified).
- M25-H closes the loop on one installed canvas: requirement → schematic → PCB → STEP → enclosure → firmware, all six gates passing with real ERC/DRC, BRep containment and a PlatformIO build, plus a clean release check (411 tests, `validate-bundle`, `doctor`, eight `npm pack --dry-run` runs).
- M26 refines the entire canvas UI around the GitHub organization mark and a precision-instrument system: shared tokens for light/dark themes, a numbered six-stage lens, telemetry strip, title-block graph nodes, a search dialog and compact metric drawers, plus responsive verified layouts at 1440 / 900 / 390 px.

**Known limitations**

- The generated schematic is a deterministic scaffold, not a datasheet-accurate circuit; PCB, STEP and firmware artifacts are not yet generated from the spec, and concrete MPNs/pin maps still come from selection.
- Manufacturing quotes and orders are deterministic simulations; nothing is uploaded and no real order is placed.
- Supplier quotes and the candidate pool are local/simulated data; verify manually before procurement.
- FEA and thermal checks are soft constraints with confidence tiers, never hard gates.
- Windows is covered by unit tests and the CI matrix but has not yet been regressed on a real machine.
- Packages are not published to npm yet; the beta installs from local tarballs.

Read the full [status page](status.md) for milestone history and boundaries.

## Feedback

Can't get through the first run? Send us the evidence — the diagnostics bundle is local-only and never uploaded.

[Beta feedback](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml){ .md-button .md-button--primary }
[Local installation](onboarding-local.md){ .md-button }
