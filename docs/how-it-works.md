# How Hermod works

[English](how-it-works.md) · [中文](how-it-works.zh.md) · [Français](how-it-works.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Hermod turns a product requirement into a set of **checked artifacts** — schematic, PCB, STEP, enclosure and firmware — by running real EDA, CAD and build tools at every step. This page explains the mechanisms behind that, and why a model saying "it's done" never counts.

## The core principle: evidence over claims

A language model can describe a plausible design. Hermod's job is to **verify** it before anything leaves your machine. Every executable step — a KiCad ERC run, a CadQuery B-rep containment check, a PlatformIO build — returns a structured **evidence envelope**:

```json
{
  "passed": true,
  "tool": "thor_run_erc",
  "library_version": "hermod-thor-erc@0.2.0",
  "evidence": [{ "kind": "report", "detail": "0 errors, 8 warnings" }],
  "errors": []
}
```

`passed` is computed by deterministic code, never by a model. When a check fails, `errors` carries a machine-readable code (for example `DRC_ERROR`, `OUT_OF_ENCLOSURE`, `FIRMWARE_PIN_NET_MISMATCH`) and the artifact is not marked ready. Missing or conflicting information never hard-fails silently — it becomes a decision card instead.

## The design loop

```
requirement ──▶ design spec ──▶ artifacts ──▶ gate evidence ──▶ decision / advance
     ▲                                                              │
     └──────────────────────── knowledge flywheel ◀────────────────┘
```

1. **Compile** a plain-language requirement into a structured design specification.
2. **Generate** real artifacts from that single specification.
3. **Check** each artifact with its real toolchain and collect evidence.
4. **Gate** the six checkpoints on that evidence — or open a decision when something is missing.
5. **Reflux** resolved decisions and observed failures back into a knowledge base that keeps recommendations honest.

## From requirement to specification

The requirement is compiled by a deterministic compiler (`buildDesignSpec`) into a specification with explicit structure:

- **functional blocks** with selection types (power, compute, sensing, interfaces);
- **power rails and loads** (input, regulated logic rail, per-load budgets);
- **typed interfaces** (I2C, USB data, power direction and voltage);
- **mechanical envelope** and material;
- **firmware target and language**;
- an **artifact plan** (`schematic`, `board`, `step`, `firmware`, `bom`), each initially `planned`.

Every default and inference is written into `assumptions` so you can see exactly what was decided for you. Capabilities Hermod cannot support — a camera, a motor, LoRa, Ethernet, an industrial bus — become explicit `required` gaps instead of guesses. The specification is read-only: it never fabricates a file.

## Generating real artifacts

Each artifact is produced from the same specification and validated by its real tool before it is written back:

| Artifact | Generator | Immediate check |
| --- | --- | --- |
| Schematic | KiCad `.kicad_sch` with embedded symbols | real `kicad-cli sch erc` |
| PCB | envelope-aware two-layer `.kicad_pcb` with decoupling and routing metrics | real `kicad-cli pcb drc` |
| STEP | board exported from KiCad | B-rep load, bounding box |
| Enclosure | CadQuery open-top shell with connector openings, ventilation and optional lid | B-rep containment against the generated cavity |
| Firmware | PlatformIO project with pin header, USB descriptor and I2C device table | manifest + pin contract, then a real `pio run` |

Generation only writes `schematicPath`, `boardPath`, `stepPath`, `enclosure` or `firmwarePath` into the contract **after** the check passes. A failed generation returns a structured error code and leaves the revision untouched.

## Six checkpoints, each gated on evidence

The orchestration layer (Heimdall) advances a canvas through six checkpoints, each defined by which evidence must pass:

| # | Checkpoint | Gated on |
| --- | --- | --- |
| 01 | Proposal | required fields, structured tree, open decisions |
| 02 | Selection | eligibility, locks, BOM completeness, simulated procurement risk |
| 03 | Electrical | real KiCad ERC/DRC, BOM and netlist consistency |
| 04 | Mechanical | B-rep containment and interference, tolerance stack-up, FEA/thermal estimates |
| 05 | Cross-domain | port direction/type, voltage, protocol and power budget |
| 06 | Debug | firmware manifest and pin mapping, real PlatformIO build |

Soft checks — linear-static FEA, 1-D thermal — are labeled with a confidence tier (`medium`, `low`) and never act as a standalone hard gate. Hard gates only pass on deterministic evidence.

## Decisions, not hard failures

When a checkpoint finds a missing or conflicting contract field, it does not abort. It opens a **decision node** on the canvas with:

- an **evidence summary** of why a decision is needed;
- **2–4 structured options**, each with cost, risk and downstream impact;
- an optional **recommendation** drawn from curated, human-reviewed knowledge (tier S/A), never from unapproved traces;
- a **free-text escape hatch** so you can override any preset.

Answering a decision writes back into the contract and moves the canvas forward. Every decision is recorded, so the reasoning stays attached to the design.

## Revision-safe canvas

The canvas is the single source of truth, and every change bumps a **revision**. Writes carry an `expectedRevision`; if another session changed the canvas first, the write is rejected with `CANVAS_REVISION_CONFLICT` rather than silently overwriting. Editing an `Accepted` or `Rejected` proposal returns it to `Draft`, so decisions always stay in sync with the design. Live clients stay in sync through an SSE stream; a long-poll fallback remains for older endpoints.

## The knowledge flywheel

Resolved decisions and observed executor failures are compressed into local traces (tier B). Promotion is deterministic and explainable:

- **B → P** by fixed thresholds (occurrence count + distinct days), reported with low/medium/high evidence strength;
- **P → A / rejected** by **human review** — an unapproved P-tier trace is never used to recommend.

Recommendations come only from curated S/A knowledge and human-approved promotions. Hermod measures recommendation adoption (accepted vs diverged, by tier and target) so the flywheel's accuracy is itself observable.

## What stays local

Canvases, traces, metrics and diagnostic bundles live under your DSH home directory. Supplier quotes, board-house quotes and orders are deterministic local simulations, clearly marked — Hermod performs **no network requests, no file uploads and no real orders**. A diagnostics bundle is assembled locally and is never uploaded automatically.

## Where to go next

- [Quick start — requirement to verified design in 10 minutes](guides/quickstart-10-minutes.md)
- [Local installation](onboarding-local.md)
- [Status & limits](status.md) for what is verified and what is simulated by design
- [Glossary](glossary.md) for the shared terminology
