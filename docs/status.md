# Hermod Status

[English](status.md) · [中文](status.zh.md) · [Français](status.fr.md)

> Pre-release: Hermod 0.1.0 is not yet published to npm; the beta installs from local tarballs.

Updated **2026-12-09**. Status is based on deterministic tests and real DSH verification, not on LLM self-reports.

Documentation is available in **English / 中文 / Français**; the portal, organization norms and every repository README follow the same split.

## Current milestones

**M23-E — Real-time change push (completed)**

- Heimdall adds a read-only long poll `canvas.watch({canvasId, since, timeoutMs?})`: local writes wake waiters immediately through `#emit`; external revisions are detected by the server every 1 second via `syncFromPersistence`; a revision change returns `{changed:true, revision, state, stage, updatedAt}`, and a timeout returns `changed:false`. It does not write a revision or emit events; on plugin unload, `dispose()` clears timers and wakes waiters.
- The canvas client replaces the 5-second polling with `canvas.watch`: after receiving a change it fetches `canvas.get` and refreshes the workspace and the canvas list; after a disconnect it retries in 2 seconds, and unmounting aborts the request.
- Installed-state verification: the browser stayed on r6, another session ran `revise` to r7, and within 111 ms the page updated and showed "Synced to r7", with no console errors.
- Boundary: long polling is still based on HTTP requests, not WebSocket/SSE; multi-process changes on a single server rely on 1-second polling detection and can later be upgraded to change-set subscriptions. Tests: Heimdall 191, eight repositories total 351.

**M23-D — Per-row CAS and multi-process write coordination (completed)**

- SQLite saves now use per-row CAS: only canvases whose revision changed are written, with `UPDATE ... WHERE id = ? AND revision = ?`; new rows are INSERTed, and any conflict rolls back the entire batch and throws `CanvasCasConflictError`. `CanvasStore` catches it, reloads the authoritative snapshot and returns `CANVAS_REVISION_CONFLICT`; the loser's local changes never overwrite the winner.
- Every canvas RPC calls `syncFromPersistence()` before dispatch in `dispatchCanvas`: higher revisions from other processes are adopted by revision, and externally deleted rows are discarded; transient read failures keep the in-memory state.
- Two real DSH processes shared the same SQLite: B wrote r5, then A's `get` saw r5; A's write with r4 was rejected (`CANVAS_REVISION_CONFLICT`), and a retry with r5 succeeded to r6; a canvas created by A was visible to B.
- Boundary: the JSON file backend remains single-process; SQLite can now detect cross-process write conflicts, but there is no push notification, so clients still rely on 5-second polling. Tests: Heimdall 190, eight repositories total 350.

**M23-C — Store migration, backup and multi-process evaluation (completed)**

- `dsh-hermod-heimdall/scripts/migrate-store.mjs`: imports the `hermod-canvases@1` JSON into SQLite; `--dry-run` only reports, a non-empty target requires `--force`, invalid entries are skipped and listed, and after writing each canvas is compared by revision/contract/history, with the source JSON left unmodified.
- `backup-store.mjs`: `VACUUM INTO` consistent backup with read-back verification; an existing target requires `--force`; no network access, no uploads.
- SQLite `save` now only upserts and does not delete unseen canvases (avoiding multiple processes wiping each other's rows); `replaceAll` is for migration only.
- ADR 0001 adds the multi-process evaluation: currently the same canvas across processes is last-writer-wins; candidate approaches are per-row CAS, change-set subscriptions and an external database, with M23-D prioritizing per-row CAS.
- Verification: migrating 2 JSON canvases gave `verified=true`, and a repeated migration returned `STORE_TARGET_NOT_EMPTY`; backup of a live SQLite database preserved 1 canvas/16,384 B and read back consistently. Tests: Heimdall 186, eight repositories total 346.

**M23-B — Single-identity sharing and multi-client sync (completed)**

- Platform fact: DSH 0.2.2-rc.5's `Principal` only has `owner`, so individual members cannot be distinguished; per the owner's decision, single-identity sharing comes first: every browser holding a DSH token shares the same SQLite canvases, while actor/member permissions are left for later.
- The canvas polls the read-only `canvas.list` every 5 seconds (paused while the page is hidden); when the current canvas's revision changes it fetches `canvas.get` and reloads automatically; the workspace refreshes automatically with the canvas revision and shows "Detected an update from another session, synced to rN".
- Polling is best-effort: failed requests keep the local snapshot; the revision after a local write is synced through a ref, so the client's own updates are not mistaken for those of another session.
- Installed-state verification: the browser stayed on r2, another session ran `revise` to r3, and within 7 seconds the page updated automatically to r3 and showed a sync notice, with no console errors.
- Tests: Canvas 42 (new polling-sync cases), eight repositories total 338.

**M23-A — Shared canvas store skeleton (SQLite, completed)**

- The decision is recorded in `docs/adr/0001-shared-canvas-sqlite.md`: SQLite + `node:sqlite`, single server process assumption, revision CAS kept in memory, multi-process write coordination listed as follow-up work.
- Heimdall adds a pluggable `CanvasPersistence` interface; `CanvasStore`'s CAS/state machine is unchanged, and the JSON file backend keeps atomic writes and `.bak`.
- `SqliteCanvasPersistence`: `canvases(id, revision, state, stage, updated_at, snapshot)`, WAL, `synchronous=NORMAL`, `busy_timeout=5000`, one `BEGIN IMMEDIATE` transaction per change; invalid rows are skipped with a warning, and a corrupt database throws `CANVAS_STORE_INVALID` and the plugin falls back to in-memory mode.
- Configuration `canvasBackend: file | sqlite` (default `file`) and `canvasDatabasePath` (default `$DSH_HOME/hermod-canvases.sqlite`); the diagnostics bundle's `runtime.storePath` reflects the current backend.
- Installed-state verification: a SQLite profile created a canvas and ran `revise` (r1→r2), with 1 row in the table; after restarting DSH the canvas, `note` and 3 history entries were restored. Tests: Heimdall 178 (6 new SQLite cases), eight repositories total 337.

**M22-C — Firmware acceptance script (completed)**

- The Bundle adds `scripts/acceptance.mjs` (`npm run acceptance`): validates the language/target/entry/sources of `hermod.firmware.json`, relative-path safety and source-file existence; optionally reads a Brokkr build result (`passed`, non-empty artifacts, existing paths, matching declared byte counts, outputting SHA-256) and the Heimdall `firmware.check` report (`pinCheck` has no mismatched/missing, `mcuRef` consistent).
- Outputs deterministic JSON (`hermod-acceptance@0.1.0`, `generatedAt` injectable) and human-readable PASS/FAIL lines; failure exits with code 1, and missing inputs only produce warnings. `validate-bundle` includes acceptance in the script packaging gate.
- Verification: the cold-start example output 3 PASS items and a "build result not provided" warning; acceptance passed for a real Brokkr build result on `/tmp/brokkr-native` (`program` 33,432 B) and output its SHA-256; unit tests cover a missing manifest, out-of-bounds paths, missing source files, build failure, missing/mismatched-byte artifacts, inconsistent pins and mcuRef conflicts.
- Tests: Bundle 20, eight repositories total 331.

**M21-F — Knowledge flywheel metrics visualization (completed)**

- Heimdall adds the read-only endpoint `knowledge.metrics`: it calls Mimir's `recommendationStats` (`hermod-recommendation-stats@0.1.0`) and returns total/tier/target/divergence/stale/disagreement statistics with JSON normalization; when Mimir is missing or the metrics call fails it returns `CANVAS_KNOWLEDGE_UNAVAILABLE`. It does not write a revision, emit events, or read the canvas.
- The top of the canvas adds a "Knowledge flywheel" button and a read-only panel: adoption rate, adopted/divergent counts, stale and divergent targets, S/A tier statistics, per-target statistics (including `ageDays`/`stale`/`divergent`) and a list of recent divergences; it is explicitly labeled "read-only, not used in recommendations". Refresh refetches; collapse hides it.
- Installed-state real DSH: `knowledge.metrics` returned 1 recommendation / 1 adoption (S tier 1/1, `sourcing · components`), and the revision stayed 1→1 before and after the call; the UI showed a `100%` adoption rate and target details, with no console errors.
- Tests: Heimdall 172, Canvas 41, eight repositories total 326.

**M22-B — Firmware gate integration (completed)**

- Heimdall's `debug` stage adds evidence rules `brokkr`/`firmware`: when the contract provides `firmwarePath` it is always checked (`requiredWhenPresent`); after the manifest/pin checks pass, Brokkr builds according to the optional `firmwareBuild` (`projectDir`/`environment`/`clean`/`timeoutSeconds`/`pioPath`); missing PlatformIO returns `PIO_MISSING`, and when there is no build configuration `buildSkipped` states the reason.
- New endpoint `firmware.build`: reads the contract's `firmwarePath` and the merged build configuration, runs `brokkr_firmware_build` through `hermodFirmware`, and writes `firmwareCheck`, `firmwareBuildResult` and the build configuration back to the contract in a single CAS (reverted to Draft + `revised` event); a missing service returns `CANVAS_FIRMWARE_UNAVAILABLE` and never passes silently.
- The workspace firmware artifact status is derived from the check and build results: check failure or build failure is `failed`, check passed with no build record is `ready`, and build passed is `ready`; new next actions are "Run firmware check / Run firmware build / Fix and rebuild firmware".
- The canvas firmware panel adds the build environment, `clean` and "Run firmware build", showing `BUILD PASS`/`BUILD FAIL`, completion time, `library_version`, artifacts and error codes.
- Real DSH: the `native` project built successfully (`program` 33,432 B), the debug gate's `brokkr` evidence passed and advanced to `Proposed`, and the workspace firmware artifact was `ready`; an undeclared environment returned `ENVIRONMENT_NOT_FOUND`, the gate blocked and generated a Critical hotspot.
- Tests: Heimdall 170, Canvas 40, other repositories unchanged, eight repositories total 323.

**M22-A — Firmware executor Brokkr and PlatformIO (completed)**

- A ninth repository, `dsh-hermod-brokkr` (firmware executor), is added: Node only handles plugin lifecycle, parameter validation and subprocess I/O, while PlatformIO invocation and evidence parsing live in `scripts/*.py`; service key `hermodFirmware`, results flow back to Kvasir through `hermod/executor-result` (`executor: "brokkr"`).
- `brokkr_platformio_probe`: locates PlatformIO in the order explicit `pioPath` → plugin config `platformIoPath` → `PLATFORMIO_PATH` → repository `.venv` → `~/.platformio/penv` → PATH; when an explicit path does not exist it returns `PIO_MISSING` directly without fallback.
- `brokkr_firmware_build`: after validating `projectDir`/`platformio.ini`/`[env:*]` and the timeout, runs `pio run` as an argv list (optionally `-t clean` first), disables progress bars and telemetry, and kills the whole process group on timeout; returns exit code, duration, error lines, output tail and `.pio/build/<env>` firmware artifacts (`firmware.bin/elf/hex`, `program`). Error codes `PIO_MISSING` / `PROJECT_NOT_FOUND` / `CONFIG_MISSING` / `ENVIRONMENT_NOT_FOUND` / `INVALID_BUILD_INPUT` / `FIRMWARE_BUILD_FAILED` / `BUILD_TIMEOUT`.
- Locally, PlatformIO Core 6.2.0 (Python 3.14.7) was installed into the repository `.venv`; the minimal `native` project `pio run -e native` passed in 13.0 s, with the `program` artifact 33,432 B. Installed state (profile tarball) passed the probe and build again with identical artifacts.
- The Bundle `cordis.patch.yml` mounts `hermod-brokkr` with dependency `^0.1.0`; `install-beta`'s package list and doctor add PlatformIO probing (missing is only a warning, with platform-specific fix commands); CI uses a three-platform matrix, and real builds that depend on PlatformIO are skipped by default.
- Tests: Brokkr 15, Bundle 15; Kvasir adds deterministic countermeasures for `PIO_MISSING`/`FIRMWARE_BUILD_FAILED` and others.

**M21-E — Knowledge flywheel metrics (completed)**

- Kvasir's `decision-resolved` traces now write `recommendedOptionId` and `recommendationTier` when the decision node carries a recommendation; the rest of the trace structure is unchanged.
- Mimir adds the pure function `computeRecommendationStats` and the tool `mimir_recommendation_stats`: it only counts decision traces that record both the recommendation and the actual choice, returning total adoption/divergence and rates, adoption rate by tier (S/A) and by target (stage/field/code), `divergent` (multiple choices for the same target), `ageDays`/`stale` (30 days by default, `now` injectable) and a list of recent divergences. Version `hermod-recommendation-stats@0.1.0`, read-only and deterministic.
- The Heimdall diagnostics bundle adds `extras.recommendationStats`: the same metric is inlined when Mimir is available and `null` when missing, without affecting the diagnostics export.
- Real DSH: the sourcing gate generated a `manual_supply` recommendation for `components` (S tier); after answering per the recommendation, Kvasir persisted a record containing `refs.recommendedOptionId`/`recommendationTier`; in installed state Mimir computed 1/1 adoption (`adoptionRate=1`), and `canvas.diagnostics`'s extras contained the same metric.
- Tests: Kvasir 12, Mimir 22, Heimdall 165.

**M21-C/D — Mechanical tolerance and power DC analysis (completed)**

- Magni adds `magni_tolerance_check` (`scripts/tolerance_check.py`): the worst-case interval of a linear dimension chain is the acceptance criterion, and the RSS interval is for reference; it outputs each dimension's tolerance share and margin. Failure codes `TOLERANCE_STACK_EXCEEDS_REQUIREMENT` / `INVALID_TOLERANCE`, high confidence, no CAD required.
- Thor adds `thor_dc_analysis` (`scripts/dc_analysis.py`): lumped DC analysis per power rail with series resistance and parallel loads, checking voltage drop, per-load voltage windows and current budget; error codes `RAIL_OVERCURRENT` / `LOAD_UNDERVOLTAGE` / `LOAD_OVERVOLTAGE` / `RAIL_COLLAPSE` / `INVALID_POWER_DC`, explicitly noted as not covering transients/AC/SPICE.
- Heimdall's evidence rules add `requiredWhenPresent`: when the contract provides `mechanicalTolerance` / `powerDc`, a failed check blocks (`executor_failed` + `Critical` hotspot), and when absent it is skipped; `EVIDENCE_CHECKS` adds `tolerance` and `dc`, with workers mapped to the corresponding service methods. The workspace attaches `dc` evidence to the "Power and energy" domain (falling back to the product root when that domain is absent), and `tolerance` is shown with the STEP artifact and mechanical cards.
- Real DSH: the out-of-tolerance stack blocked (worst case [4.1,5.1] vs requirement [4.5,4.9]), and passed after correction, advancing to `Proposed`; DC passed (5 V, 0.3 A, 15 mΩ → 4.985 V), and lowering `maxCurrent` to 0.2 A blocked with `RAIL_OVERCURRENT` and generated a `Critical` hotspot. The canvas STEP evidence card showed both checks, the power-domain evidence card showed `thor_dc_analysis` FAIL, with no console errors.
- Also fixed: after compilation the `dcAnalysis` branch's Promise was not `await`ed, causing `invalid evidence envelope` (changed to an explicit if/else).
- Tests: Heimdall 165, Thor 33, Magni 16, seven repositories total 299; no persistence Schema migration (contract fields and evidence vocabulary are incremental).

**M19-J — Windows real-machine regression and npm release preparation (preparation complete; not run / not published)**

- New cross-platform `scripts/toolchain-smoke.mjs`: probes Node / Python / `kicad-cli` / CadQuery, calls Thor `export_step.py`, `export_bom.py` and Magni `step_geometry.py` for a real KiCad/CadQuery smoke test, and finally runs `doctor --json`; results can be written as a JSON artifact. Passed on a real macOS machine: KiCad 10.0.8, CadQuery 2.8.0, STEP 8894 B, BOM 2 rows, BRep load passed, doctor with no FAIL.
- New `dsh-hermod/.github/workflows/windows-real-toolchain.yml`: `workflow_dispatch` only, checks out seven repositories, installs Chocolatey KiCad, Python 3.12 + CadQuery 2.8 and the DSH CLI on `windows-latest`, and runs all repository suites plus the same smoke script. This round it was **not committed, not pushed, not triggered**; Windows real-machine results remain pending authorization.
- The seven packages (Bundle + six plugins) add the Apache-2.0 `LICENSE` and the `license` field in `package.json`; `npm pack` includes `LICENSE` automatically.
- Pre-npm-release checks: all 7 package names are available on npmjs (HTTP 404); `npm publish --dry-run --access public` passed in all seven repositories (`latest`, public), with dependency order `thor → magni → mimir → kvasir → canvas → heimdall → bundle`. The checks found and fixed packaging hygiene issues: the Thor tarball had been carrying 11 local `scripts/__pycache__/*.pyc` files (Thor/Magni `files[]` now precisely include `scripts/*.py`, because directories under a `files` whitelist are not filtered by `.npmignore`), and the smoke script now reads the example board on a temporary copy, preventing `kicad-cli` from generating a `.kicad_prl` that enters the Bundle artifact. This machine is not logged in to npm, so nothing was **actually published**.
- Tests: Bundle 15, Heimdall 163, Canvas 40, seven repositories total 295; `npm run validate` has no errors.

**M20-D — Cross-canvas selection replay (completed)**

- Heimdall adds the read-only `selection.reviews.replay.plan`: aligns source/target canvases by `title + selection type`, returning per card `copy` / `skip` and the reason — target primary selection locked, selection type mismatch, source selection attributes/port snapshot not satisfying the target's `selectionConstraints`, already consistent with the source canvas, target card missing. The plan is read-only and writes no revision.
- New `selection.reviews.replay.apply`: under the target canvas's CAS, copies in one pass the primary selections of all replayable cards (preserving source lock state, refreshing `boundAt` and the provenance note) and their alternates, and appends a `selectionReviews` trace with `choice:'sync'` (`decisionId=sync:<sourceCanvasId>:<sourceCardId>`); when everything is skipped it writes no revision and copies no source history.
- The canvas "Review comparison" adds "Preview replay": it shows the per-card plan and skip reasons, supports "Replay to this card" and "Replay all", and refreshes the comparison automatically after applying.
- Real DSH: target main control unit RP2040 → source ESP32-S3 (revision 4→5, RP2040 as alternate, `sync` trace, visible in workspace); previewing again showed "already consistent with the source canvas" and wrote no revision; locking and the `package=QFN-56` constraint returned skip reasons respectively; the UI showed "Replayed selections for 1 card from the comparison canvas", with no console errors.
- Tests: Heimdall 163, Canvas 40, seven repositories total 295; no persistence Schema migration.

**M20-C — Batch undo and cross-canvas review comparison (completed)**

- Heimdall adds `selection.review.undo.batch`: with explicit `cardIds` it validates all first, and rejects the whole batch if any card is locked, its primary selection has changed, or the original primary selection is no longer an alternate; without explicit IDs it only processes still-undoable cards and returns the skip reasons in `skipped[]`.
- New read-only `selection.reviews.compare`: aligns multiple canvases by `title + selection type` and returns three kinds of differences, `selection` / `history` / `missing`; it writes no revision and emits no events.
- The canvas Dock adds "Undoable switches / Undo all switches", and the top workspace bar adds a "Review comparison" panel (choose another canvas, showing each canvas's MPN and latest review).
- Real DSH: after switching two cards, batch undo returned `undone=2`, `skipped=[]`, both restored to ESP32-S3 and appended undo entries; the comparison returned two differences, main control unit `selection` and communication interface `missing`; the UI worked normally, with no console errors.
- Tests: Heimdall 160, Canvas 39, seven repositories total 291; no persistence Schema migration.

**M20-B — Review batch, undo and history (completed)**

- Heimdall adds `selection.reviews` (per-card history, pending nodes, undoable switches), `selection.review.batch` (keep/defer only, switch handled card by card) and `selection.review.undo` (only undoes the latest switch that still matches the current primary selection, requires unlocked state, and reuses the alternate-promotion hard-constraint recheck).
- Undo writes `choice:'undo'` and `undoesDecisionId`; `keep`/`switch`/`undo` clear the card's deferred/free-choice Warning hotspot when there is no pending review. Workspace nodes add read-only `selectionReviews[]`, the canvas selection panel shows history and undo, and the Dock offers "Keep all / Defer all".
- Real DSH: after batch-deferring two pending reviews, `pendingCount=0`, 2 defer entries and 2 Warning hotspots; after a switch, UI undo restored ESP32-S3, put RP2040 back into alternates and appended an undo record, with no console errors.
- Tests: Heimdall 158, Canvas 37, seven repositories total 287; no persistence Schema migration.

**M20-A — Post-upgrade selection review loop (completed)**

- After an upgrade is applied, if the card already has a primary selection and alternates, Heimdall automatically generates a `selection-review.<cardId>` decision node: `keep`, `switch:<mpn>` (not offered when the primary selection is locked), `defer`.
- Switching reuses `selection.alternate.promote`'s Mimir candidate refetch and card hard-constraint validation; when constraints are not met it is rejected before answering, never leaving an "answered but not switched" decision.
- The result is written to the card contract's `selectionReviews[]`; `defer` or a free-form choice generates a `selection-review.<cardId>` Warning hotspot. The workspace attaches review nodes to their cards and treats them as the highest-priority decision action; the model tool and canvas RPC share the same service path.
- Real DSH: ESP32-S3→RP2040 switch at revision 13, with the original primary selection returned to alternates; clicking defer in another canvas UI wrote `defer` to `selectionReviews` and added 1 Warning hotspot, with no console errors.
- Tests: Heimdall 155, Canvas 35, seven repositories total 282; no persistence Schema migration (reviews use ordinary decision nodes and free-form card contracts, adding the history reason `selection-reviewed`).

**M19-I — Linux installed-state regression and Node runtime floor (completed; Windows on real hardware pending)**

- Found and fixed: `dsh@0.2.2-rc.5` requires **Node ≥ 24.9.0**, while doctor/CI/docs still targeted Node 20/22. The doctor minimum is now 24.9, all seven `package.json` files add `engines.node: ">=24.9.0"`, and CI and docs are unified on Node 24.
- Fresh Ubuntu 24.04 arm64 environment: Node 24.23.0, pnpm 9.15.9, DSH 0.2.2-rc.5, KiCad 10.0.8, CadQuery 2.8.0; the seven tarballs were installed into a fresh profile via `install-beta`, `--dump-config` expanded the six Hermod plugins, and `doctor` was `ready:true`.
- Installed-state real RPC: ERC + DRC passed; Magni geometry passed and returned `cadquery=2.8.0`; manufacturing package 4 Gerbers, DFM panel 16 pieces, impedance 53.5191 Ω, 3591 B; handoff manifest 7 files/4557 B; simulated quote 20 pieces ¥3084.8/4 days; simulated order `SIM-…`; engineering drawing 24 nodes/51 edges/12 next actions.
- Tests: the Bundle adds Node 24.9 floor cases, 272 tests in total (Bundle 15).
- Windows real hardware remains deferred, covered by unit tests and the CI matrix.

**M19-H — Linux real-machine regression (completed; Windows on real hardware pending)**

- Installed Node 22.23.5, pnpm 9.15.9, Python 3.12.3, KiCad 10.0.8 (official PPA) and CadQuery 2.8.0 (OCP 7.9.3.1) in an Ubuntu 24.04 arm64 container, all as real local installations.
- The Linux installed-state regression found that `dsh@0.2.2-rc.5` requires **Node ≥ 24.9.0**; the version floor in doctor, CI and docs was corrected from Node 20/22 to 24.9, and `engines.node` was added to all seven `package.json` files.
- All seven repositories passed `install → typecheck → test → build`: Heimdall 146, Thor 32, Magni 15, Mimir 19, Kvasir 11, Canvas 34, Bundle 14, 271 tests in total; `validate` passed.
- Real toolchain smoke: STEP export 8926 B, BOM 1 row, Magni BRep geometry loaded 2 STEP files and detected 1 interference; single-part geometry passed. `doctor` gave PASS for KiCad/CadQuery/Bundle.
- Along the way, fixed a Magni test issue where `MAGNI_TEST_PYTHON` was set but an undefined venv path was still used.
- Per the user's decision, Windows real-machine regression is deferred this round: the Windows branch is covered by unit tests (doctor candidates, venv paths, `pnpm.cmd`, `file:` normalization, `windowsHide`) and the CI matrix, and real KiCad/CadQuery verification on Windows is listed as the next step.

**M19-F — Cross-platform adaptation (completed)**

- Thor adds the shared `scripts/toolchain.py`: `KICAD_CLI_PATH` → `PATH` → platform install directory (macOS app bundle, Linux `/usr/bin`/`/snap/bin`, Windows `%ProgramFiles%\KiCad`).
- Thor/Magni default interpreters are chosen by platform (Windows `python`, others `python3`), overridable via `HERMOD_PYTHON`; the Bundle patch no longer hardcodes `python3`.
- `doctor` probes cross-platform KiCad and venvs (POSIX `.venv/bin/python`, Windows `.venv\Scripts\python.exe`) and gives platform-specific fix commands.
- `install-beta` uses `pnpm.cmd` on Windows; CI workflows use an ubuntu/macOS/windows three-platform matrix, with artifacts named by platform.
- macOS real-machine verification was extended to a real Linux container by M19-H; Windows is still covered by the CI matrix, and real-machine regression remains to be done.

**M19-E — Simulated board-house quoting and ordering (completed)**

- Heimdall `src/board-house.ts`: a replaceable `BoardHouseAdapter`, with the default `SimulatedBoardHouse` deterministically generating price and lead time from the board outline, layer count, quantity and `normal/express/economy` scenario.
- `manufacturing.quote` reads the DFM board outline and writes `contract.manufacturingQuote`; `manufacturing.order` requires a ready package + handoff manifest + quote, and generates a `simulated` receipt from a combined SHA-256 fingerprint of the files, writing `contract.manufacturingOrderReceipt`.
- No network access, no uploads, no real orders; the interface is preserved, and a real board-house adapter needs credentials and explicit authorization.
- The canvas manufacturing package Inspector adds a simulated board-house section (scenario/quantity/quote/order/receipt).

**M19-D — DFM and local handoff manifest (completed)**

- Thor `thor_check_dfm`: Edge.Cuts closure/size, panel layout and process edges, IPC-2141 microstrip impedance; reads local files only.
- Heimdall writes DFM results into the manufacturing package record when generating/rechecking, and DFM failure blocks readiness.
- `manufacturing.handoff` generates a SHA-256 handoff manifest (board + Gerbers + drill + position), `transport:'local'`, with no upload to the board house.
- The canvas manufacturing package Inspector shows the DFM section and "Generate handoff manifest".

**M19-C — Manufacturing package and readiness gate (completed)**

- Thor `thor_export_manufacturing`: KiCad `pcb export gerbers/drill/pos`, returning the Gerber/drill/position file list and dimensions.
- Heimdall `manufacturing.generate`/`manufacturing.check`: generates from `boardPath` and writes `contract.manufacturing`, deciding READY/BLOCKED from on-disk files, Edge.Cuts, drill and position row counts.
- The canvas adds a "Manufacturing package" artifact and Inspector tab; BOM gaps and DRC failures are warnings only.
- Missing source/missing executor/export failure all return structured errors and do not change the revision.

**M19-B1 — Simulated supplier quoting (completed)**

- Mimir `quoteComponent` provides structured quotes consistent with a real supplier; it is currently a deterministic simulator with five scenarios: normal/shortage/price-spike/long-lead/no-offer.
- Heimdall `quotes.refresh` writes quotes into the primary selection and recomputes stock/MOQ/lead-time risk with the existing BOM rules; a missing or failing adapter returns `CANVAS_QUOTES_UNAVAILABLE`.
- The canvas BOM details add a "Simulated quote" scenario dropdown and "Refresh quotes"; consecutive refreshes adopt the returned snapshot's revision.
- The live LCSC API adapter still awaits credential configuration; the interface is unchanged.

**M19-A2 — Firmware pin consistency (completed)**

- `hermod.firmware.json` supports the optional `mcuRef` and `pins[]{pin,net,function?}`.
- `firmware.check` compares MCU pin nets through Thor's schematic export and returns `pinCheck`.
- Error codes: MCU missing, pin missing, net mismatch, schematic missing/unavailable, duplicate pin.
- Only deterministic comparison; no build commands are executed.

**M19-A — Cross-domain consistency gate (completed)**

- The `cross_domain` stage checks the direction, type, voltage and protocol of design-tree connections.
- The contract `powerBudget` peak current is compared against the capacity of the bound power supply.
- Conflicts generate CCS decision nodes and `Critical` hotspots; a read-only `hermod_check_cross_domain` tool is added.
- No natural-language inference; when selection snapshots or ports are missing it records "not checked".

**M18-A — Procurement loop (completed)**

- BOM rows aggregate alternates, and `bom.export` outputs deterministic CSV.
- `selection.alternate.promote` promotes an alternate after revalidating hard constraints, and the original primary selection falls back to alternates.
- The canvas BOM adds an "Alternate" column and "Export CSV", and the selection panel adds "Set as primary".

**M17 — Cold-start engineering items and organization portal (completed)**

- M17-A Upgrade decision execution loop: ✅
- M17-B Selection hard constraints and locking: ✅
- M17-C Firmware artifacts and manifest check: ✅
- M17-D Cold-start engineering items: doctor, candidate coverage, S/A seeds, diagnostics bundle, sample project, local metrics, canvas backup, installer: ✅
- M17-E Organization portal: this page plus `.github/profile`, `docs/portal`: ✅

## Deterministic tests

| Repository | Command | Tests | Status |
|---|---|---|---|
| Heimdall | `pnpm test` | 191 | ✅ |
| Canvas | `pnpm test` | 42 | ✅ |
| Thor | `pnpm test` | 33 | ✅ |
| Magni | `pnpm test` | 16 | ✅ |
| Mimir | `pnpm test` | 22 | ✅ |
| Kvasir | `pnpm test` | 12 | ✅ |
| Brokkr | `pnpm test` | 15 | ✅ |
| Bundle | `pnpm test` | 20 | ✅ |
| Bundle release gate | `pnpm validate` | Structural checks | ✅ |

## Cold-start capabilities

| Capability | Location | Status |
|---|---|---|
| Local preflight | `dsh-hermod/scripts/doctor.mjs` | ✅ Node/DSH/KiCad/CadQuery/DSH_HOME/storage/disk |
| One-click install | `dsh-hermod/scripts/install-beta.mjs` | ✅ Merges profile + pnpm overrides + dry-run |
| Sample project | `dsh-hermod/examples/hello-hermod` + `sample.mjs` | ✅ KiCad/STEP/firmware/contract |
| Diagnostics bundle | Canvas "Diagnostics bundle" + `canvas.diagnostics` | ✅ Local JSON, including metrics and B-tier traces |
| Local metrics | `$DSH_HOME/hermod-metrics.jsonl` | ✅ JSONL, 5 MB rotation, no uploads |
| Canvas backup | `$DSH_HOME/hermod-canvases.json.bak` | ✅ Refreshed before every persist |
| Candidate pool coverage | `dsh-hermod-mimir/knowledge/candidates.json` | ✅ 20/20 built-in selection types |
| Seed S/A knowledge | `dsh-hermod-mimir/knowledge/seed.json` | ✅ 11 entries (S 2 / A 9) |
| Procurement BOM export | `canvas.bom.export` + canvas "Export CSV" | ✅ Includes alternates and constraint reasons |
| Alternate promotion | `canvas.selection.alternate.promote` | ✅ Revalidates constraints, original primary falls back |
| Cross-domain consistency | `hermod_check_cross_domain` + `cross_domain` gate | ✅ Direction/type/voltage/protocol/power budget |
| Firmware pin consistency | `firmware.check` + `mcuRef`/`pins[]` | ✅ Compared with Thor schematic pins/nets |
| Simulated supplier quotes | `canvas.quotes.refresh` + canvas "Refresh quotes" | ✅ Five scenarios, BOM risk recomputed live |
| Manufacturing package | `thor_export_manufacturing` + `canvas.manufacturing.*` | ✅ Gerbers/drill/position and file-level readiness checks |
| DFM / handoff manifest | `thor_check_dfm` + `canvas.manufacturing.handoff` | ✅ Outline/panel/impedance, SHA-256 local manifest |
| Simulated board house | `canvas.manufacturing.quote/order` + canvas "Simulated board house" | ✅ Deterministic quotes and simulated receipts, no network |

## Real DSH verification

- M16-D / M17-A/B/C: canvas switching, search, history, nested card layout, upgrade apply/defer, selection constraints and firmware checks were all verified in real DSH processes.
- M17-D installed state: installed via seven tarballs into a fresh DSH_HOME/profile, `--dump-config` correctly expanded the six plugin layers of `dsh-hermod`, and the web service started normally; `doctor` identified the profile, 31 canvases and the `.bak` backup.
- M17-D diagnostics bundle: in real DSH, `canvas.diagnostics` returned `hermod-diagnostics@1` (23 engineering-graph nodes, 200 Kvasir traces, metrics), and the revision was 14 both before and after reading; the canvas "Diagnostics bundle" button downloaded the JSON successfully, showing "Saved locally only", with no console errors.
- M17-D metrics/backup: after the Proposal gate, `gate.run` wrote `hermod-metrics.jsonl`; `hermod-canvases.json.bak` existed after persisting and kept the previous snapshot.
- M18-A: in real DSH, unlocking "Main control unit" → adding the RP2040 alternate → promoting (rev 29→32) made the primary selection RP2040 and automatically returned ESP32 to alternates; the BOM had 2 rows, the CSV was 409 B and contained `ESP32-S3-WROOM-1-N8R8 (Espressif) [主控单元]`; the canvas "Export CSV" downloaded successfully, with no console errors.
- M19-A: in real DSH, generated the 17-card template; `电源分配` was bound to TPS22918 (5.5 V / 2 A) and `主控单元` to ESP32-S3 (3.0–3.6 V); running the `cross_domain` gate checked 7 connections, 17/18 items passed, `5v-out → power-in` reported `INTERFACE_VOLTAGE_MISMATCH`, the canvas stayed `Draft`, and 1 `interfaces.<edgeId>` decision node (4 options) plus 1 `Critical` hotspot were generated, with no console errors.
- M19-A2: in real DSH, ran `firmware.check` on `hermod-connected.kicad_sch` — with `mcuRef=R1`, `pin 1 → Net-(R1-Pad1)` passed (`pinCheck` 1/1 matched, 1 undeclared pin); after switching to a manifest expecting `WRONG_NET` it returned `FIRMWARE_PIN_NET_MISMATCH` (0/1 matched, 1 net mismatch), with no console errors.
- M19-B1: in real DSH, repeatedly refreshed simulated quotes for ESP32-S3 (quantity 1000) — shortage: stock 500 / lead time 45 days / ¥22.12 (insufficient stock + lead time too long); normal: stock 2484 / lead time 6 days / ¥18.43 (risks cleared); price spike ¥55.29; no offer reported `NO_OFFER`; the canvas BOM details switched repeatedly with no revision conflict, and no console errors.
- M19-C: in real DSH, the fixture board exported 4 Gerbers (including Edge.Cuts)/1 drill/1 position row (3353 B), readiness READY; after deleting one Gerber the recheck returned `MANUFACTURING_FILE_MISSING` and kept the BOM warning; the canvas "Manufacturing package" Inspector showed READY/the file list, with no console errors.
- M19-F: in real DSH (installed-state Bundle patch), Thor's ERC/DRC and Magni's CadQuery geometry all ran normally through the shared `toolchain.py`: DRC passed, geometry passed and returned `cadquery=2.8.0`; ERC returned a structured `ERC_ERROR` for a fixture deliberately containing warnings (the execution succeeded, not a script crash). macOS `doctor` automatically located `/Applications/KiCad/.../kicad-cli` and CadQuery 2.8 in Magni's `.venv`.
- M19-E: in real DSH, quoting the ready manufacturing package for 100 express pieces gave ¥225.15/piece, ¥22569 total, 2-day lead time and 16 panels, written to `contract.manufacturingQuote`; the simulated order returned `SIM-700A6966` and package fingerprint `62509511…`, written to the receipt (`simulated`); the economy scenario was ¥101.4/piece, 11 days. Quoting an empty canvas and ordering without a quote both returned `CANVAS_MANUFACTURING_NOT_READY`; the canvas quoted 5 economy pieces at ¥661.6 and placed order `SIM-4485C0D7`, with no console errors.
- M23-E: the browser stayed on r6, another session ran `revise` to r7, `canvas.watch` returned the change in 111 ms, and the page summary and notice updated in sync, with no console errors.
- M23-D: two DSH processes shared SQLite — after B wrote r5, A saw r5 in sync; A's write with r4 returned `CANVAS_REVISION_CONFLICT`, and a retry with r5 succeeded to r6; a canvas created by A was visible to B.
- M23-C: migrated 2 canvases from JSON storage to SQLite (`verified=true`), and a repeated migration was rejected with `STORE_TARGET_NOT_EMPTY`; `VACUUM INTO` backup of the running shared database produced 1 canvas/16,384 B, read-back verification passed, and the backup was independently queryable.
- M23-B: while the browser stayed on r2, another session ran `revise` to r3, and polling updated the page to r3 within 7 seconds, showing "Detected an update from another session, synced to r3.", with no console errors.
- M23-A: in installed state the SQLite backend created a canvas and ran `revise` (revision 1→2), and the WAL database held 1 row (snapshot 496 B); after restarting DSH the canvas, `note` and 3 history entries were restored, and `canvas.diagnostics`'s `runtime.storePath` pointed to the SQLite file.
- M22-C: `node scripts/acceptance.mjs --project /tmp/brokkr-native --build-result m22c-build.json` returned all PASS for a real `brokkr_firmware_build` result (native, `program` 33,432 B) and output SHA-256; the sample project gave a warning when the build result was missing, and failure paths are covered by unit tests.
- M21-F: installed-state `knowledge.metrics` returned `100%` adoption (S tier 1/1, `sourcing · components`), 0 stale/divergent, and the revision stayed 1→1 before and after the call; the canvas "Knowledge flywheel" panel showed the adoption rate, tiers and targets; refresh and collapse worked normally, with no console errors.
- M22-B: in real DSH with `firmwarePath=/tmp/brokkr-native` and `firmwareBuild{environment:'native',pioPath}`, `firmware.build` returned BUILD PASS (`program` 33,432 B), the debug gate's `brokkr`/`firmware` evidence passed and the canvas advanced to `Proposed`, and the workspace firmware artifact was `ready`; after changing to `missing-env` it returned `ENVIRONMENT_NOT_FOUND`, the gate blocked and generated a Critical hotspot; the installed-state UI's "Run firmware build" showed BUILD PASS and the artifact, with no console errors.
- M19-D: in real DSH, a 20×20 mm board outline that closes, 4×4=16 pieces/64%, and 53.52 Ω (target 50±5) passed; the handoff manifest had 7 files/4319 B/SHA-256; after changing the target to 75 Ω, `IMPEDANCE_OUT_OF_TOLERANCE`, the node was BLOCKED, and the handoff manifest returned `CANVAS_MANUFACTURING_NOT_READY`, with no console errors.

## Known limitations

1. **Manufacturing packages are not uploaded; orders are simulated**: M19-E's quote/order comes from a deterministic simulator (`SIMULATED_BOARD_HOUSE`) and never accesses the network; real ordering/upload requires board-house credentials and explicit authorization.
2. **The candidate pool and quotes are local/simulated data**: candidate attributes come from the local seed cache; "Refresh quotes" and the manufacturing package's "Simulated board house" both call deterministic simulators, and the five scenarios' prices/stock/lead times are hash-generated and do not represent real suppliers; verify manually before binding and procurement.
3. **Firmware builds need local PlatformIO**: `firmware.build` and the `debug` stage's firmware evidence run a real `pio run` after manifest/pin checks pass; a missing PlatformIO returns `PIO_MISSING` and never fabricates build results; flashing/debugging is still not exposed and requires real hardware and explicit authorization.
4. **Upgrade part changes need manual selection**: M20-A automatically generates a selection review (keep/switch/defer) after apply, but never silently replaces the primary selection; switching is chosen by the engineer in the review and revalidates the card's hard constraints.
5. **FEA/thermal are soft constraints**: results carry confidence levels (linear static medium, thermal low) and cannot serve as a hard gate on their own.
6. **Knowledge flywheel metrics only cover attributable decisions**: `knowledge.metrics` only counts `decision-resolved` traces that record both the Mimir recommendation and the actual choice; free-text or recommendation-less decisions are not counted in the adoption rate and do not participate in recommendations.
7. **Shared storage is still single-identity**: the SQLite backend supports multi-client sync and cross-process per-row CAS, but DSH currently only has the owner principal, with no member permissions or user attribution yet; the JSON file backend remains single-process, and the default backend is still local JSON.
8. **Not published to the npm registry**: the beta installs from local tarballs + `pnpm.overrides`; official registry resolution still awaits confirmation of the release process.
9. **Platform verification**: macOS and Linux (Ubuntu 24.04 arm64 container) have both completed full regression with real KiCad 10.0.8 + CadQuery 2.8; Windows is wired into the CI three-platform matrix and cross-platform toolchain lookup, but has not yet been regressed on a real Windows machine.
10. **Canvas interaction**: dragging uses HTML5 dataTransfer; touch gestures and pointer-coordinate dragging are not yet supported.
11. **Cross-domain check boundaries**: only explicit ports and selection snapshots are used, with no natural-language parsing; mechanical mounting-hole/connector keep-out areas are not yet connected; a card has only one primary selection, so specific voltages for different output ports of the same power card cannot be inferred. Firmware pins are matched exactly by schematic symbol pin number/name, with no alias table.

## Next phase (suggested)

1. True change-set subscriptions (WebSocket/SSE) replacing long polling; member tokens/permissions await DSH multi-principal support.
2. M19-B2: live LCSC/Mouser quotes and stock sync (requires credentials and a cache-invalidation strategy; the M19-B1 simulated adapter has fixed the interface).
3. M19-G: real board-house adapter (credentials, upload authorization, real order receipts) and more process rules (impedance test coupons, panel V-cut); the M19-E `BoardHouseAdapter` interface stays unchanged.
4. M19-J: Windows real-machine install regression (real KiCad/CadQuery); registry publishing and signing.
