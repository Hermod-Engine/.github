# Changelog

[English](changelog.md) · [中文](changelog.zh.md) · [Français](changelog.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Release notes for Hermod packages (`dsh-hermod` and its seven plugins). `0.2.0` (2026-12-20) is the current pre-release; `0.1.0` (2026-12-14) was the initial public release.

## [Unreleased]

### Fixed

- **`doctor` profile selection** — when several profiles depend on `dsh-hermod`, prefer the highest installed bundle version, then the newest manifest, and honor `--profile <name>` / `DSH_PROFILE`.
- **`doctor` PlatformIO discovery** — look for `~/.platformio/penv` under the OS user home instead of `DSH_HOME` so PlatformIO is detected without `PLATFORMIO_PATH` or PATH.

## [0.2.0] - 2026-12-20

### Added

- **Real-time canvas updates** — authenticated SSE endpoint `GET /hermod/events` with one persistent subscription per client; `canvas.watch` long-poll remains as fallback (`M30`).
- **Enclosure connector openings** — boards report nominal connector envelopes; `magni_generate_enclosure` cuts side-wall openings and validates overlap/bounds against the board (`M31`).
- **Connection-aware PCB layout and decoupling** — generated schematics/boards include decoupling capacitors; envelope-aware placement uses weighted netlist distance, connector anchoring, bus lane ordering and returns HPWL/track-length metrics (`M32`).
- **Firmware templates and pin contract** — generated PlatformIO projects include `include/hermod_board.h`, native/ESP-IDF/Arduino templates and a pin contract cross-checked against the schematic netlist (`M33`).
- **Beta hardening** — profile backup/restore with SHA-256 manifests, toolchain version drift warnings in `doctor`, diagnostics `summary` and environment flags, trilingual error catalog, and real-toolchain CI workflows (`M34-A`).
- **Environmental and USB sensor generation depth** — pressure/IMU blocks, USB data interface detection, USB Type-C connector/data routing, USB pins in the firmware contract (`M35-A`).
- **USB CDC/HID descriptor support** — descriptor class/product metadata, `include/hermod_usb_descriptor.h` with CDC 115200 8N1 line coding or a 33-byte vendor-defined 64-byte HID report descriptor, and descriptor summaries in templates (`M35-B`, `M36-D`).
- **Firmware I²C device table** — deterministic I²C device table with addresses, device printing and deterministic sensor sample frames (`M36-A`).
- **Enclosure ventilation slots** — environmental sensing requirements derive deterministic side-wall ventilation slot arrays that Magni cuts and reports (`M36-B`).
- **Optional enclosure lid** — lid/cover wording derives a 2 mm flat lid STEP plate on top of the shell; lid thickness counts toward the envelope and the enclosure generation records the lid path, bytes and volume (`M36-E`). Environmental sensing lids get deterministic top ventilation slots (`M36-F`).
- **Stable firmware frame protocol** — `hermod-frame@1` lines per tick with `seq`, `usb`, quoted `product` and `kind=value` samples; `acceptance.mjs` validates the protocol and captured native output (`--output`) (`M36-C`).
- **Task-oriented guides and troubleshooting** — trilingual quickstart, environmental node, USB sensor device and manufacturing handoff guides, plus a troubleshooting page covering toolchain, generation, gates, firmware, sync and recovery.

### Changed

- Generated board connector descriptors include USB connectors; board grid spacing tightened for 6-pin devices.
- Schematic netlist export normalizes root-sheet `/` net prefixes (e.g. `/GND` → `GND`).
- Firmware generator now produces 6 files when USB is configured (adds the descriptor header) and 5 otherwise.
- `acceptance.mjs` schema is `hermod-acceptance@0.2.0` with frame protocol and output checks.
- Documentation gate (`check-docs.py`) now enforces full emitted error-code coverage in three languages, matching test counts across status/portal pages, and trilingual guides/troubleshooting.

### Fixed

- Confirmed native firmware output and acceptance checks now fail clearly when frames are missing, malformed, or disagree with the manifest.
- Enclosure ventilation slot conflicts are reported as structured errors (`ENCLOSURE_VENT_OVERLAP`, `ENCLOSURE_VENT_OUT_OF_BOUNDS`) without writing a STEP file.

## [0.1.0] - 2026-12-14

Initial public release of `dsh-hermod` and the seven plugins (`thor`, `magni`, `mimir`, `kvasir`, `brokkr`, `canvas`, `heimdall`).

- Six-stage design gate loop with structured evidence, CCS decision cards and risk hotspots.
- Requirement → design specification → real KiCad schematic/PCB/STEP, CadQuery enclosure, PlatformIO firmware project; simulated supplier/board-house flows; local-only data and diagnostics.
- Engineering-drawing workspace with schematic/3D/PCB views, selection/BOM constraints, debug reflux, shared SQLite canvas storage with SSE-ready sync foundations and trilingual documentation portal.
