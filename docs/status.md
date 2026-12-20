# Hermod status and limits

[English](status.md) · [中文](status.zh.md) · [Français](status.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Pre-release status — **0.2.0** published **2026-12-20** (`v0.2.0` tags, npm latest); npm installed-state regression on 0.2.0 passed **2026-12-20** (0.1.0 baseline verified 2026-12-14). `dsh-hermod@0.2.0` and its seven plugins are the current pre-release; a local tarball build can also be installed.

This page tells you what works today, how it was verified, which parts are simulated, and what is intentionally out of scope.

## Current release at a glance

| Item | Status |
| --- | --- |
| npm release | `dsh-hermod@0.2.0` + 7 plugins published on npm (`latest` = 0.2.0, `v0.2.0` tags); 0.2.0 npm installed-state regression passed |
| Automated checks | **448** passing across 8 repositories (Heimdall 254, Thor 45, Magni 21, Brokkr 22, Mimir 22, Kvasir 12, Canvas 44, Bundle 28) |
| Pre-release regression | Fresh DSH profile installed from tarballs; requirement → schematic, PCB, STEP, enclosure, firmware; all six checkpoints passed with real ERC/DRC, B-rep geometry and PlatformIO build |
| Toolchain check | `doctor` READY with Node 24/25, DSH `0.2.2-rc.5`, KiCad `10.0.8`, CadQuery `2.8`, PlatformIO `6.2` |
| Data handling | Fully local under `$DSH_HOME`; no uploads, no network order placement |

## What you can do today

| Capability | How it is verified |
| --- | --- |
| Requirement → design specification | Deterministic compiler for environmental sensor nodes (temperature, humidity, pressure, IMU) and USB sensor devices (USB Type-C connector + MCU D-/D+ pins) with a CDC/HID USB descriptor skeleton and a deterministic I²C device table; unsupported capabilities become explicit required gaps instead of guesses |
| Generate schematic and PCB | Real KiCad files with ERC/DRC run during generation; envelope-aware grid layout with decoupling capacitors and routing metrics |
| Generate STEP and enclosure | Real board STEP; CadQuery open-top enclosure with connector openings, deterministic side-wall ventilation slots for environmental sensors and an optional flat lid (counts toward envelope height, with deterministic top ventilation slots for environmental sensing); B-rep containment check passes against the generated cavity |
| Generate firmware and build | PlatformIO project with pin header, USB descriptor skeleton (`HERMOD_USB_CLASS`/`HERMOD_USB_PRODUCT`), I²C device table (`HERMOD_I2C_DEVICES`), target-specific template and the stable `hermod-frame@1` output protocol; generated USB descriptor headers cover CDC 115200 8N1 line coding and a 64-byte vendor-defined HID report descriptor; native builds emit deterministic sensor frames that acceptance validates; pin contract checked against the schematic netlist |
| Six checkpoints | Proposal, selection, electrical, mechanical, cross-domain and debug; structured evidence with error codes and file paths |
| Selection, BOM, alternates, quotes | 20 built-in selection types with constraint checks and locking; alternates can be promoted; simulated supplier quotes with five scenarios |
| Manufacturing package | Gerber, Excellon drill and position files; DFM checks for board outline, panelization and IPC-2141 microstrip impedance; local-only handoff manifest with SHA-256 |
| Simulated board-house flow | Deterministic quote and simulated order receipt (`SIM-…`); clearly marked as a simulation |
| Decisions and workspace | Decision cards with recommendations, risk hotspots, single engineering-drawing workspace, live sync, search, history and canvas comparison/replay |
| Debug and knowledge loop | Symptom localization, measured-evidence confirmation, upgrade proposals, selection reviews, B-tier traces, human-reviewed promotions and recommendation adoption metrics |
| Persistence and diagnostics | JSON store with `.bak`, optional SQLite store with migration/backup scripts, multi-process row CAS, SSE updates, local diagnostics bundle with failure summary |
| Upgrade safety | SHA-256 verified `backup-profile` / `restore-profile` scripts, toolchain version drift warnings in `doctor`, three-language error-code catalog |

## Verified installation paths

- **npm path**: fresh `web` profile `hermod-npm-020` → `dsh plugin add -w dsh-hermod@0.2.0` → `doctor` ready (10 pass / 0 warn) and `validate-bundle` clean → web app loads with 0 console errors → schematic, PCB, STEP, enclosure and native firmware generated, all six checkpoints passed with real ERC/DRC, B-rep geometry and PlatformIO build (revision 20 `Proposed`, 6 reports, 0 decisions, 0 hotspots, 17 cards); restart restores revision 20 and `acceptance.mjs` validates 3 `hermod-frame@1` frames.
- **Tarball path**: eight local packages → `install-beta.mjs` → fresh profile → full requirement-to-artifacts run, six checkpoints passed (revision 20 `Proposed`, 6 checkpoint reports, 0 open decisions, 0 hotspots), UI loaded with 25 workspace nodes and 0 console errors, SSE stream active.
- **Sample path**: `sample.mjs` produces a KiCad schematic/board, STEP, firmware manifest and contract that pass ERC/DRC, geometric containment and firmware checks; `acceptance.mjs` validates the firmware manifest, optional build/pin results, the `hermod-frame@1` protocol and captured native frames (`--output`).
- **CI**: Ubuntu, macOS and Windows matrices for every repository; npm release workflows use OIDC Trusted Publishing.

## Simulated or manual by design

- **Component data**: the candidate pool is local seed data with 22 parts covering all 20 built-in selection types; no live distributor API is connected yet. Verify stock, price and lifecycle before real purchasing.
- **Supplier quotes**: prices, stock, MOQ and lead times are deterministic simulations of five scenarios.
- **Board-house quotes and orders**: deterministic simulations; Hermod performs **no network requests, file uploads or real orders**.
- **Connector envelopes**: generated boards use nominal connector footprints for opening calculations.
- **FEA and thermal checks**: soft constraints with medium (linear-static beam) and low (1-D thermal resistance) confidence; they never act as standalone hard gates.

## Known limits

- **Design generation scope**: the starter generator targets a focused vocabulary — power input or USB Type-C, optional 3.3 V regulator, one MCU, I²C sensors (temperature, humidity, pressure/environment, IMU)/display, decoupling, pull-ups and ground. Cameras, motors, LoRa/cellular/Ethernet, industrial buses and audio are reported as required gaps rather than generated.
- **Layout**: envelope-aware grid placement is a deterministic scaffold, not a full autorouter or high-speed layout engine.
- **Firmware**: templates cover `native`, ESP32/ESP32-S3 and Arduino targets; flashing and on-device debugging are not exposed by default.
- **Windows**: unit tests and CI cover Windows paths; real KiCad/CadQuery toolchain regression on a Windows machine is still pending.
- **Collaboration**: sharing uses a single authenticated identity — everyone with the DSH token shares the same canvases; per-user permissions await multi-principal support.
- **Storage concurrency**: the SQLite backend supports multi-process coordination with row-level CAS; the JSON backend is single-process. Live updates use long-lived HTTP (SSE with long-poll fallback), not WebSocket.
- **Knowledge**: only curated S/A entries and human-approved promotions enter recommendations; level P never does. Adoption metrics are read-only.

## Privacy

Canvases, contracts, traces, metrics, generated designs and diagnostics remain under `$DSH_HOME` on your machine. The diagnostics bundle is created locally by your browser and is never uploaded automatically. Review and redact local paths before sharing it.

## Feedback

Found something broken or missing? Open [beta feedback](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml) with `doctor --json`, the diagnostics bundle, the stage/check, the error code and reproduction steps. See also [Error codes](errors.md), [Install locally](onboarding-local.md), the [cold-start checklist](cold-start-checklist.md) and the [documentation portal](index.md).
