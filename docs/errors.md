# Error codes and handling

[English](errors.md) · [中文](errors.zh.md) · [Français](errors.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Hermod always reports a structured error code instead of silently passing or failing. Use this catalog to understand what a code means and what to do next. Codes appear in evidence cards, decision cards, risk hotspots, script output and the diagnostics bundle.

## Toolchain and environment

| Code | Meaning | What to do |
| --- | --- | --- |
| `KICAD_MISSING` | `kicad-cli` was not found. | Install KiCad 10.0.8 or set `KICAD_CLI_PATH`; verify with `kicad-cli --version` and `doctor`. |
| `CADQUERY_MISSING` | The Python interpreter cannot import CadQuery. | Install `cadquery==2.8.0` in a venv and point `HERMOD_PYTHON` at that interpreter. |
| `PIO_MISSING` | PlatformIO (`pio`) was not found. | Install PlatformIO Core and set `PLATFORMIO_PATH`; project generation still works without it. |
| `CANVAS_DESIGN_UNAVAILABLE` | A design-generation executor service is not mounted. | Check that the relevant Hermod plugin is installed and the profile loads the bundle. |
| `CANVAS_DESIGN_GENERATION_FAILED` | The requested artifact could not be generated. | Read the structured detail/errors on the result; fix the reported input or tool issue and retry. |
| `CANVAS_STORE_INVALID` | The canvas store file is corrupt. | Do not overwrite it; restore the `.bak` copy or a verified backup (`restore-profile`). |

## Canvas state, decisions and revisions

| Code | Meaning | What to do |
| --- | --- | --- |
| `CANVAS_NOT_FOUND` | The canvas id does not exist. | Reload the canvas list and select an existing canvas. |
| `CANVAS_REVISION_CONFLICT` | Another session changed the canvas first. | The UI reloads the latest revision; review the updated state and retry your action. |
| `CANVAS_INVALID_TRANSITION` / `CANVAS_INVALID_STATE` | The requested lifecycle change is not allowed from the current state. | Refresh the canvas; accepted/rejected canvases return to `Draft` when modified. |
| `CANVAS_DECISION_NOT_FOUND` / `CANVAS_DECISION_INVALID` | A decision card is missing or the answer is incomplete. | Pick an offered option or provide free text; reload if another session resolved it. |
| `CANVAS_INVALID_INPUT` | A request field has an invalid value (for example an unknown scenario). | Use one of the offered values shown in the UI or docs. |
| `CANVAS_TREE_INVALID` | The design tree or referenced card is invalid. | Re-generate the suggested tree or reload the canvas snapshot. |

## Design generation

| Code | Meaning | What to do |
| --- | --- | --- |
| `DESIGN_REQUIREMENT_MISSING` | No requirement is available to compile. | Fill in the product requirement first. |
| `CANVAS_DESIGN_INCOMPLETE` | Required specification gaps exist. | Resolve the listed gaps (unsupported capabilities are reported instead of guessed). |
| `CANVAS_BOARD_ENVELOPE_TOO_SMALL` / `BOARD_ENVELOPE_TOO_SMALL` | The board does not fit the enclosure envelope. | Increase the envelope; the error reports the minimum width/depth needed. |
| `CANVAS_STEP_GENERATION_FAILED` | STEP export from the board failed. | Ensure `boardPath` exists and `kicad-cli` works, then retry. |
| `CANVAS_ENCLOSURE_ENVELOPE_TOO_SMALL` / `ENCLOSURE_ENVELOPE_TOO_SMALL` | The enclosure does not fit the envelope. | Increase the envelope; the error reports the required size. |
| `CANVAS_FIRMWARE_GENERATION_FAILED` / `FIRMWARE_TARGET_UNSUPPORTED` / `FIRMWARE_LANGUAGE_UNSUPPORTED` | Firmware project generation failed or the target/language is unsupported. | Use a supported target/language combination or next effort; read the returned message. |
| `FIRMWARE_SCHEMATIC_MISSING` | The firmware manifest declares pins but the contract has no schematic. | Generate or attach a schematic before generating/checking firmware. |
| `FIRMWARE_PIN_NET_MISMATCH` / `FIRMWARE_PIN_MISSING` / `FIRMWARE_MCU_MISSING` / `FIRMWARE_PIN_DUPLICATE` | The firmware pin contract disagrees with the schematic. | Re-generate firmware from the schematic or fix the pin declarations in `hermod.firmware.json`. |

## Electrical, mechanical and cross-domain checks

| Code | Meaning | What to do |
| --- | --- | --- |
| `ERC_ERROR` / `DRC_ERROR` / `DRC_UNCONNECTED` | KiCad reported ERC/DRC errors or unconnected items. | Open the evidence card, locate the highlighted pin/pad, fix the circuit or board, and re-run the gate. |
| `MISSING_MPN` / BOM lint findings | A BOM row lacks a required field or has a duplicate. | Complete the component selection or fix the BOM row. |
| `RAIL_OVERCURRENT` / `LOAD_UNDERVOLTAGE` / `LOAD_OVERVOLTAGE` / `RAIL_COLLAPSE` | DC power analysis found an over-budget rail or load outside its voltage window. | Adjust supply capacity, load current or rail voltage; re-run the check. |
| `INTERFACE_DIRECTION_MISMATCH` / `INTERFACE_KIND_MISMATCH` / `INTERFACE_PROTOCOL_MISMATCH` | Connected ports disagree in direction, kind or protocol. | Answer the generated cross-domain decision or change the port/selection. |
| `INTERFACE_VOLTAGE_MISMATCH` / `POWER_BUDGET_EXCEEDED` | Supply voltage differs from the target or peak current exceeds capacity. | Adjust upstream/downstream selection, add an adapter, or answer the decision card. |
| `OUT_OF_ENCLOSURE` / `COMPONENT_OVERLAP` / `INVALID_GEOMETRY` | The board/parts do not fit or overlap inside the enclosure. | Regenerate the enclosure around the current board or adjust parts/envelope. |
| `ENCLOSURE_OPENING_OVERLAP` / `ENCLOSURE_CONNECTOR_OUTSIDE_BOARD` / `ENCLOSURE_OPENING_OUT_OF_BOUNDS` | Connector openings conflict with each other or the wall. | Regenerate the board so connectors sit on the board edge, then regenerate the enclosure. |
| `TOLERANCE_STACK_EXCEEDS_REQUIREMENT` | Worst-case tolerance stack violates the requirement. | Tighten dimensions/tolerances or relax the requirement; RSS is shown as reference. |

## Selection, quotes, manufacturing and board house

| Code | Meaning | What to do |
| --- | --- | --- |
| `CANVAS_SELECTION_INVALID` | A candidate is unknown or violates the card's hard constraints. | Pick an eligible candidate or adjust `selectionConstraints`. |
| `BOM_CONSTRAINT_VIOLATION` | A bound selection no longer satisfies current constraints. | Re-bind a compliant part or update the constraints. |
| `CANVAS_QUOTES_UNAVAILABLE` / `NO_OFFER` | The quote runner failed or the simulated supplier has no offer. | Retry; `NO_OFFER` is a valid simulated scenario — try another scenario/vendor or part. |
| `MANUFACTURING_FILE_MISSING` | A file listed in the manufacturing package is gone. | Re-generate the manufacturing package and re-check readiness. |
| `CANVAS_MANUFACTURING_SOURCE_MISSING` / `CANVAS_MANUFACTURING_MISSING` | The contract lacks `boardPath` or a package has not been generated. | Set/`generate` `boardPath` first, then generate the manufacturing package. |
| `EDGE_CUTS_MISSING` / `EDGE_CUTS_OPEN` | The board outline is missing or not closed. | Close the Edge.Cuts outline on the PCB and regenerate. |
| `PANEL_FIT_FAILED` / `PANEL_TOO_FEW` / `EDGE_RAIL_TOO_SMALL` | Panelization settings cannot fit the requested panels/edge rails. | Adjust `manufacturingPanel` dimensions or quantity. |
| `STACKUP_MISSING` / `IMPEDANCE_OUT_OF_TOLERANCE` | Stackup data is absent or computed impedance is outside tolerance. | Provide `manufacturingImpedance.stackup`/rules or adjust trace geometry/target. |
| `CANVAS_MANUFACTURING_NOT_READY` | Ordering/handoff was requested before the package is READY. | Fix readiness errors (files, DFM) and re-check first. |
| `CANVAS_BOARD_HOUSE_UNAVAILABLE` | The board-house adapter failed or is missing. | Retry or use the built-in simulated adapter; real adapters require configuration. |

## Firmware build

| Code | Meaning | What to do |
| --- | --- | --- |
| `PROJECT_NOT_FOUND` / `CONFIG_MISSING` / `ENVIRONMENT_NOT_FOUND` | The PlatformIO project, `platformio.ini` or `[env:*]` is missing. | Generate the firmware project or choose an existing environment. |
| `INVALID_BUILD_INPUT` | Build input is malformed or references an unsafe path. | Check `projectDir`, environment and arguments. |
| `FIRMWARE_BUILD_FAILED` | `pio run` exited non-zero. | Read error lines/output tail in the build result, fix the code or toolchain, and rebuild. |
| `BUILD_TIMEOUT` | The build exceeded its timeout. | Increase timeout for first-time toolchain downloads or fix a hung build, then retry. |

## Trace, knowledge, backup and scripts

| Code | Meaning | What to do |
| --- | --- | --- |
| `CANVAS_KNOWLEDGE_UNAVAILABLE` | The Mimir knowledge service is not mounted or failed. | Ensure Mimir is installed and running in the DSH profile. |
| `BACKUP_TARGET_NOT_EMPTY` | The chosen backup directory already has files. | Use a new empty directory or pass `--force` deliberately. |
| `BACKUP_INTEGRITY_FAILED` / `BACKUP_MANIFEST_INVALID` / `BACKUP_PATH_UNSAFE` | A backup is missing files, has wrong hashes, or has an invalid manifest/path. | Do not restore a failed backup; create a new backup from the source machine. |
| `RESTORE_TARGET_EXISTS` | Restore would overwrite existing local files. | Review the dry-run plan; pass `--force` only when you intend to replace them. |
| `FIRMWARE_MANIFEST_MISSING` / `FIRMWARE_PATH_SAFE` findings from `acceptance` | The acceptance script found a missing manifest or unsafe path. | Fix `hermod.firmware.json` and re-run acceptance. |

## Extended tooling, generation and acceptance codes

### Toolchain and executors
| Code | Meaning | What to do |
| --- | --- | --- |
| `EXECUTOR_UNAVAILABLE` | Required executor service is not mounted or did not start. | Check that the plugin and bundle are loaded and its toolchain is installed, then re-run the gate. |
| `KICAD_EXPORT_FAILED` / `SCHEMATIC_EXPORT_FAILED` / `PCB_EXPORT_FAILED` / `NETLIST_EXPORT_FAILED` / `SCHEMATIC_PARSE_FAILED` / `PCB_PARSE_FAILED` / `NETLIST_PARSE_FAILED` | A KiCad export or parse step failed. | Open the board/schematic in KiCad, check `kicad-cli --version`, and retry. |
| `ERC_FAILED` / `DRC_FAILED` / `DRC_SCHEMATIC_PARITY` | The KiCad checker failed to run or the schematic and PCB disagree. | Re-run ERC/DRC, synchronize schematic and board, then re-check. |
| `SCHEMATIC_TOO_LARGE` / `SCHEMATIC_WRITE_FAILED` / `BOARD_TOO_LARGE` / `BOARD_WRITE_FAILED` | Generated output exceeds size bounds or cannot be written. | Check disk space and output paths, reduce design size or regenerate. |
| `INVALID_INPUT` / `INVALID_DESIGN_SPEC` / `INVALID_DRAWING` / `INVALID_FIRMWARE_SPEC` / `INVALID_ENCLOSURE_INPUT` / `INVALID_POWER_DC` / `INVALID_TOLERANCE` / `INVALID_PROBE_INPUT` | Tool or script input is malformed or outside the allowed range. | Match the parameter schema and ranges, then retry. |

### Design generation and canvas errors
| Code | Meaning | What to do |
| --- | --- | --- |
| `CANVAS_BOARD_GENERATION_FAILED` / `CANVAS_ENCLOSURE_GENERATION_FAILED` | Design artifact generation failed after validation. | Read `errors` in the result, fix the reported source or tool issue and retry. |
| `CANVAS_FIRMWARE_UNAVAILABLE` / `CANVAS_SCHEMATIC_UNAVAILABLE` / `CANVAS_MESH_UNAVAILABLE` / `CANVAS_SELECTION_UNAVAILABLE` / `CANVAS_GATE_UNAVAILABLE` | A required executor service is missing or an artifact cannot be read for preview. | Ensure all Hermod plugins are installed, generate the artifact first, and reload the canvas. |
| `CANVAS_INTERNAL` / `CANVAS_UNKNOWN_ENDPOINT` / `CANVAS_SLOT_NOT_FOUND` / `CANVAS_DEBUG_NOT_FOUND` | Unexpected internal request error or missing module slot/debug case. | Reload the canvas and update the bundle if it persists; refresh the snapshot for missing items. |
| `DRAWING_SOURCE_MISSING` / `DRAWING_EXECUTOR_UNAVAILABLE` / `DRAWING_GENERATION_FAILED` / `DRAWING_EXPORT_FAILED` / `DRAWING_PREVIEW_UNAVAILABLE` | Drawing source missing, executor unavailable/failed, or preview unavailable. | Generate schematic/board/STEP first, ensure Thor/Magni are mounted, then retry. |

### Mechanical, FEA and selection
| Code | Meaning | What to do |
| --- | --- | --- |
| `ENCLOSURE_VENT_OVERLAP` / `ENCLOSURE_VENT_OUT_OF_BOUNDS` | Ventilation slots overlap openings/each other or do not fit the wall. | Choose another edge, reduce slot count/size, or enlarge the enclosure. |
| `ENCLOSURE_SOURCE_MISSING` / `ENCLOSURE_EXPORT_FAILED` / `ENCLOSURE_LID_EXPORT_FAILED` / `ENCLOSURE_OVERLAP` | Board STEP missing, enclosure or lid export failed, or openings overlap. | Export STEP again, adjust connector positions/openings, check disk space for the lid, and retry. |
| `STEP_IMPORT_FAILED` / `MESH_FILE_NOT_FOUND` / `TESSELLATION_FAILED` / `GEOMETRY_CHECK_FAILED` | STEP import, meshing, or geometry checking failed. | Re-export STEP, verify CadQuery/OCP and the STEP path, then retry. |
| `FEA_INVALID_INPUT` / `THERMAL_INVALID_INPUT` / `FEA_SOLVE_FAILED` / `DEFLECTION_LIMIT_EXCEEDED` / `STRESS_LIMIT_EXCEEDED` / `THERMAL_LIMIT_EXCEEDED` / `CLEARANCE_VIOLATION` | Advisory FEA/thermal input, solver or limit failure, or clearance violation. | Adjust geometry/material/load or spacing; these checks are advisory unless the contract requires them. |
| `SELECTION_MISSING` / `MISSING_REF` / `INPUT_NOT_FOUND` | A required selection, reference designator, or input file is missing. | Bind the card selection, fix references, and verify input paths. |
| `BOM_BELOW_MOQ` / `BOM_INSUFFICIENT_STOCK` / `BOM_LONG_LEAD_TIME` / `BOM_NO_OFFER` / `BOM_EXPORT_FAILED` / `BOM_PARSE_FAILED` | BOM/quote risk or BOM export/parse failure. | Adjust quantity, scenario or part; re-export the BOM or fix its source. |

### Manufacturing, DFM and storage
| Code | Meaning | What to do |
| --- | --- | --- |
| `MANUFACTURING_EMPTY` / `MANUFACTURING_FILE_EMPTY` / `MANUFACTURING_BOARD_MISSING` / `MANUFACTURING_GERBER_MISSING` / `MANUFACTURING_DRILL_MISSING` / `MANUFACTURING_POSITION_EMPTY` / `MANUFACTURING_EDGE_CUTS_MISSING` / `MANUFACTURING_BOM_INCOMPLETE` / `MANUFACTURING_DRC_FAILED` / `MANUFACTURING_DFM_UNAVAILABLE` | Manufacturing package incomplete or DFM/DRC/BOM readiness checks failed. | Regenerate the package, fix outline/DRC/BOM issues, and re-check readiness. |
| `GERBER_EXPORT_FAILED` / `DRILL_EXPORT_FAILED` / `POSITION_EXPORT_FAILED` / `PCB_NOT_FOUND` | Manufacturing export failed or the board file is missing. | Verify `boardPath` and `kicad-cli`, then regenerate. |
| `CANVAS_MANUFACTURING_FAILED` / `CANVAS_MANUFACTURING_UNAVAILABLE` | Manufacturing generation failed or the Thor manufacturing service is unavailable. | Ensure Thor is mounted and the board exists, read the structured errors and retry. |
| `PANEL_SPEC_INVALID` / `STACKUP_INVALID` / `IMPEDANCE_SPEC_INVALID` | DFM panel or impedance specification is malformed. | Fix the panel/stackup/impedance structure in the contract and re-check. |
| `PANEL_LOW_UTILIZATION` | Panel utilization is below the recommended threshold. | Enlarge the panel or adjust board count/dimensions if material efficiency matters. |
| `BOARD_HOUSE_INVALID` | Board-house adapter returned an invalid response. | Retry or use the built-in simulated adapter. |
| `STORE_SOURCE_MISSING` / `STORE_SOURCE_INVALID` / `STORE_TARGET_NOT_EMPTY` / `STORE_MIGRATION_FAILED` / `STORE_DATABASE_MISSING` / `STORE_DATABASE_INVALID` / `STORE_BACKUP_FAILED` / `STORE_BACKUP_SAME_PATH` / `BACKUP_INVALID_ARGS` / `BACKUP_FAILED` / `RESTORE_FAILED` | Store migration, backup or restore input/target problem. | Check source/target paths, use an empty target or explicit `--force`, and restore only from a verified backup. |

### Firmware checks and acceptance
| Code | Meaning | What to do |
| --- | --- | --- |
| `FIRMWARE_ENTRY_MISSING` / `FIRMWARE_SOURCE_MISSING` / `FIRMWARE_MANIFEST_INVALID` / `FIRMWARE_UNSAFE_PATH` / `FIRMWARE_PATH_MISSING` / `FIRMWARE_OUTPUT_FAILED` | Firmware project files/manifest are missing, unsafe, malformed or not writable. | Fix `hermod.firmware.json` or sources/output directory and regenerate. |
| `FIRMWARE_SCHEMATIC_UNAVAILABLE` | Pin checking needs the schematic but Thor/export is unavailable. | Ensure Thor is mounted and `schematicPath` exists, then re-run the check. |
| `BUILD_RESULT_INVALID` / `FIRMWARE_MANIFEST_SHAPE` / `FIRMWARE_SOURCES_PRESENT` / `FIRMWARE_ARTIFACTS_PRESENT` / `FIRMWARE_ARTIFACT_INVALID` / `FIRMWARE_ARTIFACT_MISSING` / `FIRMWARE_ARTIFACT_PRESENT` / `FIRMWARE_BUILD_PASSED` / `FIRMWARE_CHECK_PASSED` / `FIRMWARE_PINS_MATCH` / `FIRMWARE_MCU_MISMATCH` / `FIRMWARE_FRAME_PROTOCOL` / `FIRMWARE_FRAMES_VALID` / `FIRMWARE_OUTPUT_MISSING` | Acceptance check finding for malformed results, artifacts, pins or frame output. | Fix the referenced firmware project or captured output and re-run `acceptance.mjs`. |

For error codes not listed here, use the message text and the `details`/`errors` returned with the tool result, or attach the diagnostics bundle to [beta feedback](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml). See [Local installation](onboarding-local.md), [Cold-start checklist](cold-start-checklist.md) and [Status and limits](status.md).
