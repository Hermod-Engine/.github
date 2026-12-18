# 画布 RPC 参考

[English](rpc.md) · [中文](rpc.zh.md) · [Français](rpc.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Heimdall 在 `/hermod/*` 下提供的认证 HTTP 桥。请求使用 DSH JSON-RPC 信封，并经 `connection.admit`（启动 token 或 cookie）鉴权。`GET /hermod/events` 是 Server-Sent Events 流，推送 `revision` 事件并每 15 秒心跳。

## 传输

| 端点 | 用途 |
| --- | --- |
| `POST /hermod/<method>` | 带 `method` 与 payload 的 JSON-RPC 请求。 |
| `GET /hermod/events?canvasId=<id>&since=<revision>` | SSE revision 流；不可用时回退 `canvas.watch` 长轮询。 |

## 方法

`dispatchCanvas` 接受的画布方法（每个方法校验 payload 字段；画布写入使用 revision CAS）。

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

## 说明

所有方法返回 `{ ok: true, value }` 或 `{ ok: false, error: { code, message } }`。只读方法（`list`、`get`、`workspace`、`design.spec`、`diagnostics`、`knowledge.metrics`、`bom.*` 读取、`selection.*` 预览/复核读取、`watch`、`impact`、`mesh`、`schematic`、`drawings.preview`、`manufacturing.check`）不会推进 revision。

另见[工具参考](tools.zh.md)、[错误码目录](../errors.zh.md)与 [ADR 0001](../adr/0001-shared-canvas-sqlite.zh.md)。
