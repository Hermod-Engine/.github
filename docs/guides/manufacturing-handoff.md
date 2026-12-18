# Guide: manufacturing package, DFM and local handoff

[English](manufacturing-handoff.md) · [中文](manufacturing-handoff.zh.md) · [Français](manufacturing-handoff.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

This guide covers the path from a generated PCB to a fabrication package, DFM checks, a local-only handoff manifest and the simulated board-house flow. Nothing here uploads files or places real orders.

## Prerequisites

- A generated board (`boardPath`) that passes DRC.
- Thor mounted for Gerber/drill/position export and DFM.
- Optional contract fields for panelization and impedance, for example `manufacturingPanel` and `manufacturingImpedance`. Fill them only with your fabricator's real rules; without them DFM marks those checks as not checked.

## Step 1 — Generate and check the manufacturing package

Open the manufacturing package tab in the inspector or call the `manufacturing.generate` endpoint with the canvas id. Hermod runs `kicad-cli` for Gerber, Excellon drill and position CSV, then normalizes the package and runs DFM:

- board outline presence and closure (0.02 mm tolerance);
- optional panelization: columns/rows, panel count, utilization and edge rails;
- optional IPC-2141 microstrip impedance against the declared stackup/rules.

Generation writes `contract.manufacturing` and resets the canvas to `Draft`. A readiness check verifies every listed file with `statSync`, edge cuts, drill/position rows, and records BOM gaps or the latest DRC failure as warnings. Missing sources or executors return structured codes (`CANVAS_MANUFACTURING_SOURCE_MISSING`, `CANVAS_MANUFACTURING_UNAVAILABLE`) without changing the revision.

## Step 2 — Generate the local handoff manifest

When readiness is READY, click **Generate handoff manifest** or call `manufacturing.handoff`. Hermod computes SHA-256 for the board, Gerbers, drill and position files and writes `contract.manufacturingHandoff` with `transport: "local"` and the order quantity (default 5). **No network requests, uploads or real orders are performed.** If the package is not READY the call fails with `CANVAS_MANUFACTURING_NOT_READY`.

## Step 3 — Simulated board-house quote and order

The manufacturing package inspector includes a simulated board-house section:

1. Choose a scenario (`normal`, `express`, `economy`), quantity and optional layers.
2. Request a quote — deterministic price and lead time derived from the board outline, layers and quantity; saved to `contract.manufacturingQuote`.
3. Place a simulated order — requires a READY package, a saved quote and a handoff manifest; the package fingerprint is a hash of the handoff file hashes and the receipt is marked `simulated` (`SIM-…`).

The entire flow is deterministic and offline. A real board-house adapter only needs to implement the same interface once credentials and explicit authorization are configured.

## Limits

- Drill and position exports come from the generated board; review them in your fab's viewer before production.
- DFM is a focused preflight (outline, panelization, impedance), not a full fabricator rule deck.
- The handoff manifest is local-only; transmitting files to a manufacturer is deliberately out of scope.

See [Errors and handling](../errors.md) for manufacturing and DFM error codes, and [Status and limits](../status.md) for what is simulated.
