# Référence RPC du canevas

[English](rpc.md) · [中文](rpc.zh.md) · [Français](rpc.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Pont HTTP authentifié exposé par Heimdall sous `/hermod/*`. Les requêtes utilisent l’enveloppe JSON-RPC DSH et sont admises via `connection.admit` (jeton de lancement ou cookie). `GET /hermod/events` est un flux Server-Sent Events avec événements `revision` et battement toutes les 15 s.

## Transport

| Endpoint | Rôle |
| --- | --- |
| `POST /hermod/<method>` | Requête JSON-RPC avec `method` et payload. |
| `GET /hermod/events?canvasId=<id>&since=<revision>` | Flux SSE de révision ; repli sur le long-poll `canvas.watch`. |

## Méthode

Méthodes canevas acceptées par `dispatchCanvas` (payload validé par méthode ; les écritures utilisent le CAS de révision).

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

Toutes les méthodes renvoient `{ ok: true, value }` ou `{ ok: false, error: { code, message } }`. Les méthodes en lecture seule (`list`, `get`, `workspace`, `design.spec`, `diagnostics`, `knowledge.metrics`, lectures `bom.*`, lectures/prévisualisations `selection.*`, `watch`, `impact`, `mesh`, `schematic`, `drawings.preview`, `manufacturing.check`) n’avancent pas la révision.

Voir la [référence des outils](tools.fr.md), le [catalogue d’erreurs](../errors.fr.md) et l’[ADR 0001](../adr/0001-shared-canvas-sqlite.fr.md).
