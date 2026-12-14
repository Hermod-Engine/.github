# Hermod cold-start checklist

[English](cold-start-checklist.md) · [中文](cold-start-checklist.zh.md) · [Français](cold-start-checklist.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Pre-release: `dsh-hermod@0.1.0` and its seven plugins are on npm; the latest pre-release build can also be installed from local tarballs.

Use this list for your first run. Tick each item to confirm the full journey works on your machine: install → canvas → requirement to real artifacts → checks → selection and manufacturing → debug → diagnostics. If something fails, attach the diagnostics bundle to [beta feedback](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml).

## A. Environment and installation

- [ ] Node.js is 24 LTS or newer (minimum 24.9.0)
- [ ] `pnpm --version` is 9.x and `dsh --version` is `0.2.2-rc.5`
- [ ] `kicad-cli --version` works (KiCad 10.0.8), or `KICAD_CLI_PATH` points to it
- [ ] `$HERMOD_PYTHON -I -c "import cadquery; print(cadquery.__version__)"` prints 2.8
- [ ] `PLATFORMIO_PATH --version` works (optional; needed only for real firmware builds)
- [ ] `doctor.mjs` reports no `FAIL`, and every `WARN` has a clear fix or is intentionally skipped
- [ ] Hermod is installed either from npm (`dsh plugin add -w dsh-hermod@0.1.0`) or from seven local tarballs with `install-beta.mjs`
- [ ] `dsh --profile hermod` starts and Hermod appears in the left sidebar

## B. Workspace and proposal

- [ ] Create a new canvas; the product node appears on the engineering-drawing workspace
- [ ] Fill in name, purpose, constraints and enclosure size in the product requirement form; writing back the contract increases the revision
- [ ] Generate the suggested engineering tree (product → domains → function cards → deliverables)
- [ ] Refresh the page; the canvas, tree and contract are restored
- [ ] The canvas switcher shows a meaningful title and lists your canvases
- [ ] `⌘K` / `Ctrl+K` / `/` search finds cards, selections and next actions; `Esc` clears it

## C. Requirement to real artifacts

- [ ] In the product design tab, reading the design specification shows function blocks, power rails, interfaces, firmware and any explicit gaps
- [ ] "Generate schematic" writes a real `.kicad_sch` and runs ERC; the result shows component and net counts
- [ ] "Generate PCB" produces a board that fits the enclosure envelope and runs DRC; layout metrics (HPWL, routed track length, bus lanes) appear
- [ ] "Generate STEP" exports the board model and records its path and byte size
- [ ] "Generate enclosure" builds an open-top enclosure around the board, adds connector openings where needed, and reports the interior cavity
- [ ] "Generate firmware" creates a PlatformIO project with `platformio.ini`, source, `hermod.firmware.json` and `include/hermod_board.h`
- [ ] Firmware check reports the pin contract result (for example `U2: 4/4 matched`) against the generated schematic
- [ ] A generation failure returns a structured error code and leaves the revision unchanged
- [ ] An envelope too small for the board returns `CANVAS_BOARD_ENVELOPE_TOO_SMALL` (or the enclosure equivalent) with the required size

## D. Checks and evidence

- [ ] The proposal, selection, electrical, mechanical, cross-domain and debug checkpoints can be run from the canvas
- [ ] The electrical gate runs real ERC and DRC; evidence cards show PASS/FAIL, `library_version` and error codes
- [ ] The mechanical gate runs a real B-rep containment check against the board STEP and enclosure interior
- [ ] The debug gate runs a real PlatformIO build and records the artifact size
- [ ] A short-circuit board fails DRC with `DRC_ERROR` and locates the offending pads/refs
- [ ] The 3D / PCB top views render the real STEP mesh and highlight interference regions or DRC points
- [ ] Evidence "Locate" jumps to the schematic pin, geometry annotation or PCB point
- [ ] Cross-domain checks catch voltage (`INTERFACE_VOLTAGE_MISMATCH`), protocol (`INTERFACE_PROTOCOL_MISMATCH`), direction/kind conflicts and over-budget current (`POWER_BUDGET_EXCEEDED`), with decision cards and Critical hotspots
- [ ] Optional FEA/thermal failures create Warning hotspots; required failures block and create Critical hotspots
- [ ] If DC power data or mechanical tolerance are present, their checks run and failures block; when absent they are skipped

## E. Decisions, selection and BOM

- [ ] Missing required fields become decision cards with options, a recommended choice when knowledge exists, and a free-text escape hatch
- [ ] Answering a decision writes it back to the contract and returns the canvas to `Draft`
- [ ] Selection candidates cover the built-in selection types (MCU, temperature sensor, USB, enclosure, firmware, etc.)
- [ ] Binding a primary selection updates BOM quantities; hard constraints disable ineligible candidates
- [ ] A locked primary selection cannot be replaced until unlocked
- [ ] Adding an alternate and promoting it to primary re-checks constraints and moves the old primary to alternates
- [ ] "Export CSV" produces a BOM with MPN, quantity, references, alternates, quote, lock, risk and constraint columns
- [ ] Simulated supplier quote scenarios (normal, shortage, price-spike, long-lead, no-offer) update availability and lead-time risks

## F. Manufacturing and simulated ordering

- [ ] "Generate manufacturing package" produces Gerber, drill and position files and shows READY
- [ ] Deleting a package file and re-checking returns `MANUFACTURING_FILE_MISSING` and BLOCKED
- [ ] DFM shows edge-cut closure, optional panel layout/utilization and optional impedance results; spec problems block readiness
- [ ] "Generate handoff manifest" lists SHA-256 hashes with `transport=local` and uploads nothing
- [ ] Simulated board-house quote changes with scenario and quantity; simulated order returns a `SIM-…` receipt and persists it
- [ ] Quoting or ordering before the package is ready returns `CANVAS_MANUFACTURING_NOT_READY`

## G. Debug, upgrades and knowledge

- [ ] Submitting a debug symptom highlights candidate cards
- [ ] Every suggested check requires measured evidence before it can pass
- [ ] Confirming a debug session records a level-B trace locally
- [ ] Upgrade proposals generate decision cards; `apply` adds upgrades/acceptance to the card and `defer` adds a Warning hotspot
- [ ] When a card with a primary selection receives a selection-related upgrade, a selection review appears with keep / switch / defer options
- [ ] Knowledge search over level-B traces marks `promotionRequired`; level-P entries never appear in recommendations
- [ ] The knowledge flywheel panel shows read-only recommendation adoption metrics

## H. Data, backup and feedback

- [ ] The "Diagnostics bundle" button downloads a local JSON containing snapshot, workspace, metrics and traces
- [ ] `$DSH_HOME` contains your canvas store (`.json` or `.sqlite`), traces and generated designs
- [ ] After a second write the `.bak` canvas copy exists (JSON backend)
- [ ] SQLite migration/backup scripts work if you enabled the SQLite backend
- [ ] You have reviewed [Status and limits](status.md) and know which data is simulated
- [ ] You can report a failure with `doctor --json`, the diagnostics bundle (redacted), stage, error code and steps to reproduce
