# Hermod Cold-Start Checklist

[English](cold-start-checklist.md) · [中文](cold-start-checklist.zh.md) · [Français](cold-start-checklist.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Pre-release: Hermod 0.1.0 is published on npm (`dsh-hermod@0.1.0` plus seven plugin packages); the beta can still install from local tarballs.

For the first week of the beta: tick each item to confirm that "install → canvas → gates → drawings → debug → diagnostics" is fully reproducible. If any step fails, please report it with the diagnostics bundle.

## A. Environment and installation

- [ ] Node.js ≥ 24.9 (24 LTS recommended)
- [ ] `pnpm --version` is 9.x
- [ ] `dsh --version` is `0.2.2-rc.5`
- [ ] KiCad 10.0.8 is available: `kicad-cli --version`, or installed in the platform default directory (macOS app bundle / Linux `/usr/bin` / Windows `%ProgramFiles%\KiCad`); set `KICAD_CLI_PATH` if necessary
- [ ] `$HERMOD_PYTHON -I -c "import cadquery; print(cadquery.__version__)"` is 2.8
- [ ] Windows uses `python` and `.venv\Scripts\python.exe`; macOS/Linux use `python3` and `.venv/bin/python` (`HERMOD_PYTHON` overrides the default)
- [ ] All eight tarballs are present (Bundle + seven plugins, including `dsh-hermod-brokkr`)
- [ ] `install-beta.mjs --dry-run --json` shows 7 `file:` dependencies and the `dsh-hermod` bundle
- [ ] After a real install, `node_modules/dsh-hermod/package.json` exists
- [ ] `doctor.mjs` reports no `FAIL`; all known `WARN`s have a fix recorded

## B. Canvas and proposal

- [ ] `dsh --profile hermod` starts and Hermod appears in the left sidebar
- [ ] Creating a canvas succeeds and the product node is visible
- [ ] Fill in name/purpose/constraints; the revision increases after the contract is written back
- [ ] Generate the engineering suggestion tree (about 17 function cards)
- [ ] After refreshing the page, the canvas, tree and contract are restored
- [ ] The canvas dropdown shows a deterministic title (requirement name or root card title)

## C. Component selection and CCS

- [ ] When gate fields are missing, a decision node is generated instead of a hard error
- [ ] The decision card shows a Mimir recommendation (S/A) or "no basis yet"
- [ ] After a manual supplement, the decision answer is written back to the contract and the canvas returns to `Draft`
- [ ] Selection candidates cover: `compute.mcu`, `sense.temperature.i2c`, `interface.usb`, `mechanical.enclosure`, `firmware.application`
- [ ] After binding the primary selection, the BOM aggregate quantity is correct
- [ ] After setting hard constraints, candidates that do not satisfy them are disabled
- [ ] After locking the primary selection it cannot be replaced; after unlocking it can be replaced
- [ ] After adding an alternate, the "Alternate" column is visible in the BOM details
- [ ] Promoting an alternate to primary succeeds; the original primary falls back to an alternate and hard constraints are re-checked
- [ ] The BOM downloaded via "Export CSV" includes the alternate and constraint-issue columns
- [ ] After "Refresh quotes" with the "shortage" scenario, the BOM shows insufficient stock/long lead time; switching back to "normal" clears the risk (simulated data)

## D. Electrical and mechanical evidence

- [ ] The electrical gate runs ERC; the evidence card shows PASS/FAIL, `library_version`, error codes
- [ ] The electrical gate runs DRC; the short-circuit fixture returns `DRC_ERROR` and locates the pad
- [ ] The mechanical gate runs the STEP geometry check
- [ ] The geometry view renders a real triangle mesh (WebGL or software rasterization)
- [ ] The evidence card's "Locate in schematic / Locate in geometry" can focus the violation location
- [ ] A failed optional cross-domain FEA/thermal check only generates a `Warning` hotspot
- [ ] After binding a 5 V supply to a 3.3 V MCU, running the `cross_domain` gate returns an `INTERFACE_VOLTAGE_MISMATCH` decision node and a Critical hotspot
- [ ] Protocol mismatch (e.g., a UART source connected to an I2C target) returns `INTERFACE_PROTOCOL_MISMATCH`
- [ ] When the contract peak current exceeds the capacity of the bound supply, `POWER_BUDGET_EXCEEDED` is returned

## E. Drawings and firmware

- [ ] Generate a schematic SVG and preview it inline
- [ ] Generate a PCB drawing SVG
- [ ] Generate BOM / netlist and return row counts
- [ ] Export STEP; `stepPath` is written back to the contract
- [ ] Generate a mechanical drawing SVG
- [ ] Firmware manifest check PASSes; when the manifest is missing it returns `FIRMWARE_MANIFEST_MISSING`
- [ ] After declaring `mcuRef` and `pins[]`, PASS when pins match the schematic nets; `pinCheck` shows the match count
- [ ] An expected net error returns `FIRMWARE_PIN_NET_MISMATCH`; a missing pin returns `FIRMWARE_PIN_MISSING`
- [ ] Declaring `pins[]` while the contract lacks `schematicPath` returns `FIRMWARE_SCHEMATIC_MISSING`
- [ ] A failed drawing generation does not advance the revision or fabricate paths
- [ ] After setting `boardPath`, "Generate manufacturing package" produces Gerber/drill/position files and shows READY
- [ ] After deleting any file in the package, "Re-check" returns `MANUFACTURING_FILE_MISSING` and shows BLOCKED
- [ ] When the contract lacks `boardPath`, it returns `CANVAS_MANUFACTURING_SOURCE_MISSING` and the revision is unchanged
- [ ] After configuring `manufacturingPanel`, DFM shows the panel count and utilization; an edge rail that is too small returns `EDGE_RAIL_TOO_SMALL`
- [ ] After configuring `manufacturingImpedance`, DFM shows the computed impedance; when the target deviates, `IMPEDANCE_OUT_OF_TOLERANCE` blocks readiness
- [ ] Once ready, "Generate handoff manifest" returns a SHA-256 file list, `transport=local`, and nothing is uploaded
- [ ] When not ready, `manufacturing.handoff` returns `CANVAS_MANUFACTURING_NOT_READY`

## F. Debug and knowledge reflux

- [ ] After submitting symptoms, candidate function cards are located
- [ ] Each suggestion must carry evidence to pass
- [ ] After all pass, the session is `confirmed` and Kvasir writes `debug-confirmed`
- [ ] Upgrade proposals can generate `upgrade.<cardId>` decision nodes
- [ ] apply writes the card's `upgrades/acceptance`; defer writes `deferredUpgrades` + a Warning hotspot
- [ ] Mimir search of level-B traces marks `promotionRequired`
- [ ] Level-P promotion records never appear in recommendations

## G. Cold-start tools

- [ ] `sample.mjs` generates `~/hermod-sample/contract.json` with all paths absolute
- [ ] The sample contract can complete a Proposal → Mechanical gate run
- [ ] The canvas "Diagnostics bundle" downloads successfully; the JSON contains canvas/workspace/metrics/kvasirTraces
- [ ] `$DSH_HOME/hermod-canvases.json.bak` exists after the second write
- [ ] `$DSH_HOME/hermod-metrics.jsonl` contains `gate.run` or `canvas.event`
- [ ] After deleting/corrupting the main canvas file, DSH refuses to overwrite silently (back up before testing)

## H. Feedback

- [ ] Submit [beta feedback](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml)
- [ ] Attach `doctor --json` and the diagnostics bundle (sensitive paths checked)
- [ ] Note the failing stage, check name, error code and reproduction steps
