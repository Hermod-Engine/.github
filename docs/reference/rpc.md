# Canvas RPC reference

[English](rpc.md) · [中文](rpc.zh.md) · [Français](rpc.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Authenticated HTTP bridge exposed by Heimdall under `/hermod/*`. Requests use the DSH JSON-RPC envelope and are admitted through `connection.admit` (launch token or cookie). `GET /hermod/events` is a Server-Sent Events stream with `revision` events and a 15-second heartbeat.

## Transport

| Endpoint | Purpose |
| --- | --- |
| `POST /hermod/<method>` | JSON-RPC request with `method` and payload. |
| `GET /hermod/events?canvasId=<id>&since=<revision>` | SSE revision stream; falls back to `canvas.watch` long-poll. |

## Method

Canvas methods accepted by `dispatchCanvas` (payload fields are validated per method; canvas writes use revision CAS).

| Method |
| --- |
| `list` |
| `get` |
| `workspace` |
| `design.spec` |
| `design.generate` |
| `diagnostics` |
| `knowledge.metrics` |
| `watch` |
| `open` |
| `debug.cases` |
| `debug.report` |
| `debug.confirm` |
| `debug.resolve` |
| `debug.upgrades` |
| `debug.apply-upgrades` |
| `bom.aggregate` |
| `bom.completeness` |
| `bom.export` |
| `firmware.check` |
| `firmware.build` |
| `quotes.refresh` |
| `manufacturing.generate` |
| `manufacturing.check` |
| `manufacturing.handoff` |
| `manufacturing.quote` |
| `manufacturing.order` |
| `selection.types` |
| `selection.candidates` |
| `selection.bind` |
| `selection.alternate` |
| `selection.alternate.remove` |
| `selection.alternate.promote` |
| `selection.lock` |
| `selection.constraints` |
| `selection.reviews` |
| `selection.review.batch` |
| `selection.review.undo` |
| `selection.review.undo.batch` |
| `selection.reviews.compare` |
| `selection.reviews.replay.plan` |
| `selection.reviews.replay.apply` |
| `tree.propose` |
| `tree.move` |
| `tree.connect` |
| `tree.disconnect` |
| `tree.card.selection-type` |
| `tree.card.status` |
| `revise` |
| `answer` |
| `assign` |
| `remove` |
| `impact` |
| `gate` |
| `mesh` |
| `schematic` |
| `drawings.generate` |
| `drawings.preview` |
| `hotspot` |

## Notes

All methods return `{ ok: true, value }` or `{ ok: false, error: { code, message } }`. Read-only methods (`list`, `get`, `workspace`, `design.spec`, `diagnostics`, `knowledge.metrics`, `bom.*` read, `selection.*` preview/review reads, `watch`, `impact`, `mesh`, `schematic`, `drawings.preview`, `manufacturing.check`) do not advance the revision.

See [tool reference](tools.md), [error catalog](../errors.md) and [ADR 0001](../adr/0001-shared-canvas-sqlite.md).
