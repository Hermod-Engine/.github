# Troubleshooting

[English](troubleshooting.md) · [中文](troubleshooting.zh.md) · [Français](troubleshooting.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Hermod reports structured error codes instead of silently passing or failing. Start with `doctor`, read the error code and evidence detail, then use the matching section below. For the full code list see [Error codes and handling](errors.md); for task walkthroughs see the [guides](guides/quickstart-10-minutes.md).

## First checks

```bash
node node_modules/dsh-hermod/scripts/doctor.mjs
kicad-cli --version
python3 -c "import cadquery; print(cadquery.__version__)"
pio --version
```

- Node.js must be ≥ 24.9.0 (`dsh@0.2.2-rc.5` requires it).
- `doctor` reports READY/WARN/FAIL; a missing optional tool (KiCad, CadQuery, PlatformIO) is a WARN with a fix command, not a fake pass.
- Export the diagnostic bundle from the canvas header before asking for help; it stays local unless you attach it to feedback.

## Toolchain problems

### `KICAD_MISSING` or export errors (`KICAD_EXPORT_FAILED`, `SCHEMATIC_EXPORT_FAILED`, `PCB_EXPORT_FAILED`, `NETLIST_EXPORT_FAILED`)

- Install KiCad 10.0.8 or point `KICAD_CLI_PATH` at `kicad-cli`.
- macOS default: `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`; Linux `/usr/bin/kicad-cli`; Windows `%ProgramFiles%\KiCad\<version>\bin\kicad-cli.exe`.
- Open the board/schematic in KiCad if a parse or export step fails; re-run the design generation or gate after fixing.

### `CADQUERY_MISSING` or geometry failures (`STEP_IMPORT_FAILED`, `TESSELLATION_FAILED`, `GEOMETRY_CHECK_FAILED`)

- Install `cadquery==2.8.0` into a Python venv and set `HERMOD_PYTHON` to that interpreter. Magni tests can use `MAGNI_TEST_PYTHON`; the plugin uses `HERMOD_PYTHON` or its platform default.
- Re-export the board STEP and check `stepPath` is present. Missing CadQuery is reported, never treated as a passing geometry check.

### `PIO_MISSING`, `ENVIRONMENT_NOT_FOUND`, `FIRMWARE_BUILD_FAILED`, `BUILD_TIMEOUT`

- Install PlatformIO Core 6.x (`pio`) and set `PLATFORMIO_PATH` if it is not on `PATH`. Project generation works without it; building requires it.
- `ENVIRONMENT_NOT_FOUND`: choose an environment declared in `platformio.ini` (the generator defaults to the target name).
- First-time PlatformIO toolchain downloads can take minutes; increase the build timeout instead of retrying blindly.

## Design generation problems

- `CANVAS_DESIGN_INCOMPLETE`: resolve the required gaps listed by the design specification (unsupported cameras/motors/radios appear as gaps).
- `CANVAS_DESIGN_UNAVAILABLE` / `CANVAS_*_UNAVAILABLE`: a plugin service is not mounted (Thor/Magni/Brokkr/Mimir). Check the DSH profile loads the bundle and plugins.
- `BOARD_ENVELOPE_TOO_SMALL` / `CANVAS_BOARD_ENVELOPE_TOO_SMALL`: the error reports required width/depth; enlarge the mechanical envelope or reduce parts.
- `ENCLOSURE_ENVELOPE_TOO_SMALL`: enlarge the envelope or regenerate the board/enclosure; the error includes required dimensions.
- `ENCLOSURE_VENT_OVERLAP` / `ENCLOSURE_VENT_OUT_OF_BOUNDS`: ventilation slots collide with openings or do not fit the wall; change edges, slot count/size or enclosure dimensions.
- `DRAWING_SOURCE_MISSING`: generate the prerequisite artifact first (schematic → PCB → STEP → mechanical drawing).
- Failed generation never advances the revision; re-check the canvas revision after another session may have changed it (`CANVAS_REVISION_CONFLICT` reloads the latest state).

## Gates, evidence and decisions

- A failing gate stays in `Draft` and creates a risk hotspot or decision card. Open the evidence card, read the code/error and path, fix the artifact, then re-run the gate.
- `OUT_OF_ENCLOSURE` / `COMPONENT_OVERLAP`: the board or parts do not fit the enclosure; generate the enclosure around the current board or adjust the part/envelope.
- `ERC_ERROR` / `DRC_ERROR` / `DRC_UNCONNECTED`: open the evidence card and locate the highlighted pin or pad; fix the schematic/board and re-run.
- Soft constraints (`FEA_INVALID_INPUT`, deflection/stress/thermal limit, `CLEARANCE_VIOLATION`) carry confidence levels and are advisory unless the contract requires them.
- Cross-domain conflicts produce CCS decision nodes (`interfaces.<edgeId>`); answer one of the options or provide free text, then re-run the gate.

## Firmware and acceptance

- `FIRMWARE_MANIFEST_MISSING` / `FIRMWARE_MANIFEST_INVALID` / `FIRMWARE_SOURCE_MISSING`: fix `hermod.firmware.json` or regenerate the firmware project.
- `FIRMWARE_PIN_NET_MISMATCH` / `FIRMWARE_PIN_MISSING` / `FIRMWARE_MCU_MISSING`: regenerate firmware from the schematic or correct `mcuRef`/`pins[]`.
- `FIRMWARE_FRAME_PROTOCOL` / `FIRMWARE_FRAMES_VALID`: the project lacks `HERMOD_FRAME_PROTOCOL` / `HERMOD_FRAME v1` output or the captured frames do not match the manifest. Rebuild after changing the manifest and pass `--output` with captured stdout.
- `FIRMWARE_OUTPUT_MISSING`: check the stdout capture path; pass a file that exists.
- Flashing and on-device debugging are intentionally not exposed by default; they need real hardware and explicit authorization.

## Canvas sync, storage and recovery

- `CANVAS_REVISION_CONFLICT`: another session wrote first. The client reloads the authoritative snapshot; review it and retry instead of replaying stale writes.
- Live updates use SSE `/hermod/events` with a long-poll fallback (`canvas.watch`). If updates stop, check the DSH process is reachable; the client retries after 2 seconds.
- `CANVAS_STORE_INVALID` / `STORE_DATABASE_INVALID`: do not overwrite the store. Restore `.bak` or a verified backup with `restore-profile.mjs`.
- Before upgrading, create a backup:

```bash
node node_modules/dsh-hermod/scripts/backup-profile.mjs --out <empty-dir>
```

  Restore only after verifying (hash checks run first):

```bash
node node_modules/dsh-hermod/scripts/restore-profile.mjs --backup <dir> --dry-run
node node_modules/dsh-hermod/scripts/restore-profile.mjs --backup <dir> --force
```

## Simulated and local-only behavior

- Component candidates are local seed data; supplier quotes, board-house quotes and orders are deterministic simulations. Hermod performs no network uploads and no real orders.
- The community/board-house/real distributor adapters require credentials and explicit authorization; do not treat simulated output as purchasing data.
- Sharing uses the single authenticated DSH identity: everyone with the DSH token shares canvases; per-user permissions await multi-principal support.

## Still stuck?

Open a [beta feedback issue](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml) with `doctor --json`, the diagnostics bundle, the stage/check, the error code and reproduction steps. See also [Error codes](errors.md), [Cold-start checklist](cold-start-checklist.md) and [Status and limits](status.md).
