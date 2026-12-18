# Glossary

[English](glossary.md) · [中文](glossary.zh.md) · [Français](glossary.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Common terms used across Hermod docs, the canvas UI, tool outputs and error messages. Each entry links to the guide or reference that covers it in depth.

| Term | Meaning |
| --- | --- |
| **Canvas** | A design workspace record (`CanvasSnapshot`) holding the requirement contract, decisions, hotspots, history, gate reports and optional design tree. Persisted locally under `$DSH_HOME`. |
| **Contract** | The structured JSON attached to a canvas: `requirement`, artifact paths (`schematicPath`, `boardPath`, `stepPath`, `firmwarePath`), `enclosure`, `design`, `manufacturing*`, selections and review records. Gates validate fields in the contract. |
| **Revision / CAS** | Every write increments `revision`. Writes pass `expectedRevision`; a mismatch returns `CANVAS_REVISION_CONFLICT` and reloads the authoritative snapshot. Editing an `Accepted` or `Rejected` canvas returns it to `Draft`. |
| **Stage / Checkpoint** | The six ordered design gates: `proposal`, `sourcing`, `electrical`, `mechanical`, `cross_domain`, `debug`. Passing advances the canvas; failure keeps it in `Draft` and records evidence. |
| **Gate report** | Structured result stored in `gateReports`: tool, passed flag, library version, errors, evidence lines and details. |
| **Evidence envelope** | The common executor result shape: `{ passed, evidence, library_version, errors, details }`. Never a bare "done" from a model. |
| **Design specification** | Deterministic compilation of a requirement into blocks, rails, interfaces, envelope, firmware configuration (pins, I²C devices, USB descriptor) and gaps (`buildDesignSpec`, version `hermod-design-spec@0.1.0`). |
| **Scaffold vocabulary** | The focused set of circuits and structures the generators support (power input, 3.3 V regulation, one MCU, I²C sensors/display, USB Type-C, enclosure, firmware targets). Unsupported features become explicit required gaps. |
| **Design tree / Card** | The proposed function hierarchy (product → domain → feature → artifact). Each card has ports, status (`Draft`/`Accepted`/`Rejected`/`Withdrawn`), an optional `selectionType`, primary `selection` and `alternates`. |
| **Decision node (CCS)** | A card created when information is missing or conflicting; it carries evidence, 2–4 options with cost/risk/downstream text, optional recommendation, and a free-text escape hatch. |
| **Recommendation** | A Mimir suggestion attached to a decision node from curated S/A knowledge; includes option, tier, confidence, basis and downstream impact. P-level data never enters recommendations. |
| **Risk hotspot** | A severity-tagged note (`Critical` / `Warning` / `Info`) on a decision or contract field; sorted in the workspace and linked to evidence. |
| **Artifact** | A generated file or package tracked in the contract: schematic, PCB, STEP, enclosure, firmware, drawings, manufacturing package. |
| **Workspace projection** | Read-only graph built from the snapshot (`canvas.workspace`): product, domains, cards and artifacts with badges, readiness and deterministic `nextActions`. Reading never bumps a revision. |
| **Next action** | Deterministic prioritized action derived by the workspace projection (answer decision, fill contract, run gate, generate artifact, review BOM, open debug). |
| **Selection / Hard constraint** | A bound component with an attribute/port snapshot. Card constraints (`min`/`max`/`equals`/`includes`) reject ineligible candidates; locked selections must be unlocked before replacement. |
| **Alternate / Promote** | Back-up parts attached to a card (up to 8). Promotion re-fetches the Mimir candidate, re-checks constraints and swaps it into the primary, moving the old primary to alternates. |
| **Selection review** | A decision created after a selection-related upgrade is applied: `keep`, `switch:<mpn>` (if unlocked) or `defer`; recorded in card `selectionReviews[]` with undo/batch/compare/replay support. |
| **BOM** | Aggregated bill of materials with alternates, quote risk, lock state and constraint issues; exported as deterministic CSV. |
| **Supplier quote** | Deterministic simulated offer (price, stock, MOQ, lead time) in five scenarios; real distributor adapters need credentials and authorization. |
| **Manufacturing package** | Gerber, Excellon drill and position CSV produced by `kicad-cli`, with readiness check and DFM preflight (outline, panelization, IPC-2141 impedance). |
| **Handoff manifest** | Local-only SHA-256 list of package files (`transport: "local"`); Hermod performs no uploads. |
| **Board house** | Pluggable quote/order adapter; the built-in one is a deterministic simulation (`SIM-…` receipts) with no network calls. |
| **Soft constraint** | Advisory check (linear beam FEA medium confidence, 1-D thermal low confidence) that reports limits without blocking unless the contract requires it. |
| **Knowledge tiers (S/A/P/B)** | Curated S/A entries can guide recommendations; B-tier traces come from Kvasir and must be promoted through deterministic thresholds (B → P) and human review (P → A/Rejected). P never participates in recommendations. |
| **Trace / Reflux** | Kvasir records events (decisions, hotspots, revisions, debug confirmations, executor failures) compressed to symptom, root cause and countermeasure as B-tier JSONL traces under `$DSH_HOME`. |
| **Debug case / Upgrade** | A recorded symptom with deterministic candidate cards, measured-evidence gate and upgrade proposals convertible into `upgrade.<cardId>` decisions that write upgrades/acceptance or deferrals. |
| **SSE / Watch** | Live canvas updates via `GET /hermod/events` (`revision` events, 15 s heartbeat) with `canvas.watch` long-poll fallback. |
| **Doctor** | Bundle preflight (`scripts/doctor.mjs`) checking Node, DSH, KiCad, CadQuery, PlatformIO, storage, disk and version drift with repair hints. |
| **Local-only** | All canvases, traces, metrics, generated designs and diagnostics stay under `$DSH_HOME`; diagnostics bundles are assembled in the browser and never uploaded automatically. |

See also [Guides](guides/quickstart-10-minutes.md), [Model tools reference](reference/tools.md), [Canvas RPC reference](reference/rpc.md), [Error codes](errors.md) and [Contributing](contributing.md).
