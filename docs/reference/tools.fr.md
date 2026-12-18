# Référence des outils de modèle

[English](tools.md) · [中文](tools.zh.md) · [Français](tools.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Tous les outils enregistrés par les plugins Hermod. Noms, descriptions et paramètres sont extraits des sources par `scripts/generate_reference.py` ; les descriptions restent en anglais.

## Heimdall

| Outil | Paramètres | Description |
| --- | --- | --- |
| `hermod_advance_stage` | `stage`, `contract`, `canvasId` | Advance a Hermod design stage (proposal, sourcing, electrical, mechanical, cross_domain, debug) against its contract. Returns structured gate evidence. When required contract fields are missing, it returns clarification_required with CCS decision nodes instead of a hard error. Electrical and mechanical stages also run real Thor/Magni evidence checks; required failures return executor_failed and mark Critical hotspots. Open a canvas by omitting canvasId, and omit contract to gate the contract already stored on the canvas. |
| `hermod_check_cross_domain` | `canvasId` | Run the deterministic cross-domain consistency check over a canvas design tree. Compares typed ports and selection attribute snapshots on provides/interface/depends edges (direction, kind, voltage, protocol) and checks the contract power budget against bound power-source capacity. Read-only: it never writes the canvas. Use hermod_advance_stage with stage cross_domain to record conflicts as CCS decision nodes. |
| `hermod_generate_board` | `canvasId`, `outputPath`, `expectedRevision` | Materialize the design specification into a deterministic two-layer KiCad PCB through Thor, run kicad-cli DRC, and write boardPath back to the canvas as Draft. Placement and routing are a scaffold for the beta circuit vocabulary; error-level DRC violations or unconnected items fail the tool, and missing KiCad or Thor returns structured evidence instead of a fabricated board. |
| `hermod_generate_design` | `canvasId`, `outputPath`, `expectedRevision` | Materialize the design specification into a real KiCad schematic through Thor, run kicad-cli ERC, and write schematicPath back to the canvas as Draft. Rejects incomplete specifications with required gaps and never fabricates ERC results; if KiCad or Thor is missing the tool fails with structured evidence. |
| `hermod_generate_design_spec` | `canvasId`, `requirement` | Compile a structured requirement into a deterministic design specification: functional blocks, selection types, power rails, interfaces, mechanical envelope, firmware target, artifact plan and explicit gaps. This is a read-only plan; it does not fabricate KiCad, STEP or firmware files. Pass canvasId to use the canvas contract, requirement to compile a standalone requirement, or both to override fields. |
| `hermod_generate_enclosure` | `canvasId`, `outputPath`, `expectedRevision` | Generate a real CadQuery enclosure shell around the board STEP, inside the requirement mechanical envelope. Writes contract.enclosure (interior/outer/wall thickness/supports) and contract.design.enclosure, reopens Draft, and leaves the interior box ready for the existing mechanical gate. Requires contract.stepPath and a mechanical envelope; a missing step returns CANVAS_DESIGN_INCOMPLETE, a too-small envelope returns CANVAS_ENCLOSURE_ENVELOPE_TOO_SMALL, and missing Magni returns CANVAS_DESIGN_UNAVAILABLE instead of a fabricated shell. |
| `hermod_generate_firmware` | `canvasId`, `outputPath`, `expectedRevision` | Generate a real PlatformIO firmware project from the design spec (platformio.ini, entry source, hermod.firmware.json), write firmwarePath/firmwareCheck/firmwareBuild back to the canvas as Draft, and leave it ready for the existing Brokkr build gate. Requires a complete design spec; missing Brokkr returns CANVAS_FIRMWARE_UNAVAILABLE and unsupported targets/languages return CANVAS_FIRMWARE_GENERATION_FAILED instead of fabricated files. |
| `hermod_generate_step` | `canvasId`, `outputPath`, `expectedRevision` | Export the generated KiCad PCB as a real STEP model through Thor, write stepPath back to the canvas as Draft, and leave the file ready for the existing mechanical gate (magni_geometry_check). Requires contract.boardPath; a missing board returns CANVAS_DESIGN_INCOMPLETE and a missing Thor returns CANVAS_DESIGN_UNAVAILABLE instead of a fabricated model. |
| `hermod_get_canvas` | `canvasId` | Read a Hermod CCS canvas: state, stored contract, decision nodes with resolutions, and severity-sorted risk hotspots. |
| `hermod_resolve_canvas` | `canvasId`, `decision` | Accept or reject a Proposed CCS canvas. Only a Proposed canvas can be resolved; the resulting state change is recorded in canvas history for Kvasir. |
| `hermod_resolve_decision` | `canvasId`, `nodeId`, `optionId`, `freeText`, `fieldValue` | Record an answer to a CCS decision node. Supply optionId, freeText (the escape hatch), and/or fieldValue; a fieldValue is written back into the canvas contract. Editing an Accepted/Rejected canvas returns it to Draft. |
| `hermod_revise_proposal` | `canvasId`, `patch`, `expectedRevision` | Apply a structured proposal revision to a canvas contract. Editing an Accepted/Rejected canvas returns it to Draft, and the returned reason lists the changed field paths for review. |

## Thor

| Outil | Paramètres | Description |
| --- | --- | --- |
| `thor_check_dfm` | `projectPath`, `panel`, `impedance` | Run a deterministic manufacturing DFM preflight on a KiCad PCB: Edge.Cuts presence/closure, board size, panelization fit (edge rail, columns/rows/utilization), and microstrip impedance against a declared stackup. Local-only; no board-house upload. |
| `thor_check_environment` | Aucun paramètre. | Probe the local electrical toolchain (Python, kicad-cli, pcbnew) and return structured evidence. Missing KiCad is reported as a structured KICAD_MISSING error, never a crash. |
| `thor_dc_analysis` | `rails` | Run a deterministic lumped DC analysis over supply rails: series resistive drop, per-load voltage window, and current budget. Closed-form arithmetic with high confidence for static budgets; not a substitute for SPICE transient or AC analysis. |
| `thor_export_bom` | `projectPath`, `outputPath`, `fields`, `labels`, `excludeDnp`, `kicadCliPath` | Export a KiCad schematic BOM to CSV through kicad-cli and return the parsed rows. Use thor_lint_bom afterwards to validate refs, MPN, and quantities. |
| `thor_export_manufacturing` | `projectPath`, `outputDir`, `layers`, `kicadCliPath` | Export a KiCad manufacturing package (Gerber layers, Excellon drill, and CSV position file) through kicad-cli. Returns per-group file lists, byte sizes, Edge.Cuts presence, and position row/side counts; structured KICAD_MISSING/PCB_NOT_FOUND/GERBER_EXPORT_FAILED/DRILL_EXPORT_FAILED/POSITION_EXPORT_FAILED errors. |
| `thor_export_netlist` | `projectPath`, `outputPath`, `format`, `kicadCliPath` | Export a KiCad schematic netlist through kicad-cli. Supports kicadsexpr, kicadxml, cadstar, orcadpcb2, spice, spicemodel, pads, and allegro. |
| `thor_export_pcb` | `projectPath`, `outputPath`, `layers`, `kicadCliPath` | Export a KiCad PCB layer drawing to SVG through kicad-cli in single-file mode. Returns the SVG path, byte size, layer list and structured KICAD_MISSING/PCB_NOT_FOUND/PCB_EXPORT_FAILED errors. |
| `thor_export_schematic` | `projectPath`, `outputDir`, `kicadCliPath` | Export a KiCad schematic to SVG and parse its kicadsexpr netlist into components and nets for schematic views and net highlighting. Returns the SVG path and parsed net/component data; KiCad SVG output has no net ids, so highlighting keys off reference designators. |
| `thor_export_step` | `projectPath`, `outputPath`, `kicadCliPath` | Export a KiCad PCB to STEP through kicad-cli. When KiCad is missing, returns structured KICAD_MISSING evidence instead of guessing; input and export failures are structured errors too. |
| `thor_generate_board` | `spec`, `outputPath`, `outputDir`, `validate`, `kicadCliPath` | Generate a deterministic two-layer KiCad PCB from a Hermod design specification with connectivity-aware functional placement, decoupling proximity and length-ordered bus lanes, then validate it with real kicad-cli DRC. The board is electrically connected but not a production layout; error-level DRC violations or unconnected items fail the result, warnings remain evidence, and missing KiCad returns KICAD_MISSING. |
| `thor_generate_schematic` | `spec`, `outputPath`, `outputDir`, `validate`, `kicadCliPath` | Generate a deterministic KiCad schematic from a Hermod design specification and validate it with real kicad-cli ERC. Supports the beta circuit vocabulary (power input, 3.3 V regulation, one MCU, I2C sensors/display, pull-ups, decoupling capacitors, ground flag); missing KiCad returns KICAD_MISSING instead of claiming a validated schematic. |
| `thor_lint_bom` | `components` | Lint a JSON BOM for missing or duplicate reference designators, missing MPN, and invalid quantity. Returns normalized rows and structured errors; runs as a Python subprocess. |
| `thor_run_drc` | `projectPath`, `outputPath`, `kicadCliPath` | Run KiCad DRC through kicad-cli with JSON output. Error-level violations and unconnected items fail the result; warnings and exclusions are evidence. Returns KICAD_MISSING when KiCad is unavailable. |
| `thor_run_erc` | `projectPath`, `outputPath`, `kicadCliPath` | Run KiCad ERC through kicad-cli with JSON output. Error-level violations and unconnected items fail the result; warnings and exclusions are evidence. Returns KICAD_MISSING when KiCad is unavailable. |

## Magni

| Outil | Paramètres | Description |
| --- | --- | --- |
| `magni_check_environment` | Aucun paramètre. | Probe the local mechanical toolchain (CadQuery, OCP, FreeCAD) and return structured evidence. Missing CAD tooling is a structured CADQUERY_MISSING result, never a crash. |
| `magni_export_drawing` | `stepPath`, `parts`, `view`, `outputPath` | Project one STEP shape or a multi-part assembly to a hidden-line SVG mechanical drawing through CadQuery/OCP. Returns the SVG path and bounds in details; DRAWING_SOURCE_MISSING / CADQUERY_MISSING are structured results, never crashes. |
| `magni_export_mesh` | `stepPath`, `parts`, `tolerance`, `maxTriangles` | Tessellate one STEP shape or a multi-part assembly through CadQuery/OCP and return a bounded render mesh (vertices, triangle indices, per-part offsets, bounds) in details for real-geometry previews. |
| `magni_fea_check` | `lengthMm`, `widthMm`, `thicknessMm`, `boundary`, `load`, `material`, `elements`, `safetyFactorRequired`, `deflectionLimitMm` | Run a linear-static Euler-Bernoulli beam FEM as a soft mechanical constraint. Reports max deflection, bending stress, and safety factor with medium confidence; never blocks on its own. |
| `magni_generate_enclosure` | `envelope`, `boardStepPath`, `outputPath`, `wallThicknessMm`, `clearanceMm`, `floorThicknessMm`, `supportDiameterMm`, `supportHeightMm`, `supportInsetMm`, `connectors`, `openingMarginMm`, `ventilation`, `lid` | Generate a deterministic open-top enclosure shell around a real board STEP through CadQuery/OCP. The shell adds 2 mm walls, a 2 mm floor and four board supports around the board bounding box, cuts side-wall openings for the supplied connectors and optional ventilation slots, cuts side-wall openings and optional ventilation slots, optionally adds a flat lid plate, then verifies it fits the mechanical envelope. Returns the STEP path, outer/interior boxes, support positions, opening boxes, vent boxes and lid details; ENCLOSURE_ENVELOPE_TOO_SMALL / ENCLOSURE_OPENING_OVERLAP / ENCLOSURE_CONNECTOR_OUTSIDE_BOARD / ENCLOSURE_VENT_OVERLAP / ENCLOSURE_VENT_OUT_OF_BOUNDS / ENCLOSURE_LID_EXPORT_FAILED / CADQUERY_MISSING are structured results. |
| `magni_geometry_check` | `parts`, `enclosure` | Load STEP parts through CadQuery/OCP and run exact BRep checks: enclosure containment, pairwise interference, obstacle interference, and AABB clearance. Returns CADQUERY_MISSING as structured evidence when the CAD kernel is unavailable. |
| `magni_interference_check` | `components`, `enclosure` | Check axis-aligned component boxes against an enclosure interior, obstacles, and clearances. Deterministic pure-Python geometry; no CAD kernel required. Returns structured violations for Heimdall and Kvasir. |
| `magni_thermal_check` | `heatW`, `areaMm2`, `ambientC`, `maxTemperatureC`, `layers` | Estimate steady-state temperature through a layer stack using a 1D thermal resistance network. Low-confidence soft constraint for early thermal screening, not a coupled FEA. |
| `magni_tolerance_check` | `dimensions`, `requirement` | Compute a deterministic worst-case tolerance stack-up with an advisory RSS interval. Lengths are millimetres; the requirement is the acceptance interval. Closed-form arithmetic, no CAD kernel required. |

## Brokkr

| Outil | Paramètres | Description |
| --- | --- | --- |
| `brokkr_firmware_build` | `projectDir`, `environment`, `clean`, `timeoutSeconds`, `pioPath` | Build one PlatformIO project (`pio run`) and return structured evidence: exit code, duration, error lines, and firmware artifacts under .pio/build/<env>. Telemetry and progress bars are disabled; no network access is initiated beyond what PlatformIO itself downloads. |
| `brokkr_generate_firmware` | `outputDir`, `firmware`, `environment` | Generate a deterministic PlatformIO project from a design-spec firmware target: platformio.ini, a C/C++ template entry, a generated include/hermod_board.h pin/feature/USB-descriptor/I2C-device header, hermod.firmware.json and a README. Supports native, ESP32/ESP32-S3 (ESP-IDF for C, Arduino for C++), and Arduino targets for STM32/RP2040/nRF52/ATmega. Does not run PlatformIO; FIRMWARE_TARGET_UNSUPPORTED / FIRMWARE_LANGUAGE_UNSUPPORTED are structured results. |
| `brokkr_platformio_probe` | `pioPath` | Probe the local PlatformIO Core install and return structured evidence. A missing PlatformIO install is reported as PIO_MISSING, never a crash. |

## Mimir

| Outil | Paramètres | Description |
| --- | --- | --- |
| `mimir_knowledge_stats` | Aucun paramètre. | Report curated knowledge counts by tier and the number of readable Kvasir B-tier traces. |
| `mimir_list_promotions` | `tier` | List promoted knowledge entries by tier (P pending review, A approved and recommendable, Rejected). |
| `mimir_promote_candidates` | Aucun paramètre. | Promote all deterministic B-to-P candidates into the promotion store. Promoted entries are tier P and never recommend until a human approves them to A. |
| `mimir_promotion_candidates` | Aucun paramètre. | Scan B-tier traces and return deterministic B-to-P promotion candidates. No writes; P entries still cannot recommend. |
| `mimir_recommend_decision` | `stage`, `field`, `evidence`, `options` | Recommend one CCS decision option from curated S/A knowledge. B-tier traces are never used here; unknown fields return found=false. |
| `mimir_recommendation_stats` | `staleDays` | Report knowledge-flywheel health: adoption and deviation of Mimir recommendations, per-target staleness, and divergent choices. Computed only from decision-resolved B traces that recorded both the recommendation and the chosen option; read-only. |
| `mimir_review_promotion` | `id`, `decision`, `reviewer` | Human review of a P promotion: approve moves it to A (recommendable), reject marks it Rejected (never recommendable). |
| `mimir_search_traces` | `text`, `limit`, `stage`, `field`, `code`, `executor`, `tool` | Search Kvasir B-tier reflux traces read-only by text and/or structured stage, field, code, executor, and tool filters. Results are observations only and are marked promotionRequired=true. |

## Kvasir

| Outil | Paramètres | Description |
| --- | --- | --- |
| `kvasir_recent_traces` | `limit` | Read recent B-tier Hermod reflux traces (symptom, root cause, countermeasure) captured from canvas events and executor failures. |

## Related

Voir [référence RPC](rpc.fr.md), le [catalogue d’erreurs](../errors.fr.md) et les [guides](../guides/quickstart-10-minutes.fr.md).
