# ADR 0001: 共享画布使用 SQLite 服务端数据库

[English](0001-shared-canvas-sqlite.md) · [中文](0001-shared-canvas-sqlite.zh.md) · [Français](0001-shared-canvas-sqlite.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> 预发布：Hermod 0.2.0 已发布到 npm（`dsh-hermod@0.2.0` 及七个插件包）；内测仍可通过本地 tarball 安装。

- 状态：已接受（2026-12-09）
- 决策者：项目负责人（选择 SQLite）
- 相关里程碑：M23-A

## 背景

画布目前由 Heimdall 的 `CanvasStore` 以原子写入的单个 JSON 文件持久化（`$DSH_HOME/hermod-canvases.json`）。DSH Web 服务本身已是一个本机服务器，但数据只对单个进程、单个用户可见：

- 多人协作时无法共享同一画布；
- 多次部署/容器化时 JSON 文件难以并发写入与备份；
- 后续需要按用户记录操作归属、权限与审计。

项目负责人已决定：**协作/共享画布使用服务端数据库**，并指定使用 **SQLite**。

## 决策

1. Heimdall 引入可插拔的 `CanvasPersistence` 接口，`CanvasStore` 保持内存中的权威快照、revision CAS 与状态机不变，只把加载/保存委托给后端。
2. 新增 `SqliteCanvasPersistence`，使用 Node 内置的 `node:sqlite`（`DatabaseSync`），不引入原生编译依赖。
3. 默认后端仍为本地 JSON 文件（`canvasBackend: 'file'`），保持既有部署与 `.bak` 备份行为不变；共享部署显式设置：
   ```yaml
   canvasBackend: sqlite
   canvasDatabasePath: /var/lib/hermod/hermod-canvases.sqlite
   ```
4. 数据库 schema（M23-A 最小集）：
   ```sql
   CREATE TABLE canvases (
     id TEXT PRIMARY KEY,
     revision INTEGER NOT NULL,
     state TEXT NOT NULL,
     stage TEXT NOT NULL,
     updated_at TEXT NOT NULL,
     snapshot TEXT NOT NULL
   );
   ```
   - `snapshot` 存储完整 `CanvasSnapshot` JSON，仍由 `parseSnapshot` 做防御式校验；
   - `revision/state/stage/updated_at` 冗余为列，便于后续查询、索引与审计，不改变快照语义；
   - 非法 JSON 行会被跳过并告警，不覆盖原数据。

## 并发与一致性

- **单服务器进程假设**：M23-A 假定一个 DSH 服务进程持有权威内存状态；多个操作者通过同一进程的 RPC 并发访问，`CanvasStore` 的 revision CAS 继续生效。
- 每次变更在一个 `BEGIN IMMEDIATE` 事务中重写全部画布行；WAL 模式 + `busy_timeout=5000` 保证读一致性。
- 初始化失败（文件不是 SQLite、路径不可写）抛出 `CANVAS_STORE_INVALID`；插件捕获后**禁用本次会话持久化并降级为内存模式**，不会覆盖未知文件。
- 多进程写协调（例如两个 DSH 实例共用同一数据库）不在本 ADR 范围内，列为后续工作；届时需要按行 CAS 或服务器端锁，而不是全量重写。

## 安全

- 数据库文件位于服务端（默认 `$DSH_HOME/hermod-canvases.sqlite`），不进入画布、契约、诊断包或 Git。
- 现有 `/hermod/*` 路由继续复用 `connection.admit` 鉴权；数据库本身不保存供应商/板厂凭证。
- 文件权限沿用 DSH_HOME 的部署策略；共享部署建议将目录限制为服务账号可读写。

## 迁移与降级

- 本地文件模式保持默认，已有 JSON 不需要迁移即可继续使用。
- 切换到 SQLite 后，首次启动创建空库；需要导入旧画布时使用后续提供的导出/导入工具（M23-C），本 ADR 不做隐式迁移。
- SQLite 模式下不写 `hermod-canvases.json.bak`；崩溃安全由事务与 WAL 保证。在线备份可使用 `VACUUM INTO`（后续提供脚本）。

## 备选方案

- **PostgreSQL**：并发与运维能力更强，但需要额外服务与凭证；用户明确选择 SQLite。接口保持通用，未来可增加 Postgres 实现。
- **better-sqlite3**：API 成熟，但需要原生编译，跨平台 CI 成本高；`node:sqlite` 在 DSH 要求的 Node ≥24.9 中可用。
- **继续使用 JSON 文件**：无法满足共享/并发与审计需求，仅作为默认本地模式保留。

## 身份与授权（M23-B 决定）

当前 DSH 0.2.2-rc.5 的 `PrincipalMap` 只有 `owner` 一种身份，`connection.admit` 能区分已认证/未认证，但无法区分具体成员。项目负责人决定先做**单身份共享**：

- 所有持有 DSH 启动 token/cookie 的浏览器视为同一 `owner`，共享同一 SQLite 画布；
- 多客户端通过画布轮询 `canvas.list` 发现 revision 变化并自动重载（5 秒间隔，页面隐藏时暂停）；
- actor 归属、成员白名单与只读/编辑权限留到 DSH 支持多 principal 或自建成员 token 后再实现。

## 迁移与备份（M23-C）

- `dsh-hermod-heimdall/scripts/migrate-store.mjs`：把 `hermod-canvases@1` JSON 导入 SQLite。`--dry-run` 只报告不建库；目标非空需 `--force`；逐条用 `parseSnapshot` 校验，非法条目跳过并列出；写入后重新读取并逐画布比对（含 revision 与完整快照），`verified=true` 才成功。源 JSON 不修改。
- `dsh-hermod-heimdall/scripts/backup-store.mjs`：用 `VACUUM INTO` 生成一致性快照，读回备份逐画布比对；目标存在需 `--force`；不联网、不上传。
- 正常 `save` 改为**只 upsert、不删除**未见画布，避免两个写者互相清行；`replaceAll` 仅供迁移工具使用。（此前全量重写会在多进程共享数据库时删除其他进程新增的行。）

## 多进程写协调评估

- 现状：`CanvasStore` 的 revision CAS 在内存中完成，SQLite 只保证单次事务原子性。两个 DSH 进程共享同一数据库时，编辑同一画布是最后写入者获胜，且不会触发 `CANVAS_REVISION_CONFLICT`。
- 候选方案：
  1. **按行 CAS**：`UPDATE ... WHERE id = ? AND revision = ?`，写前从数据库读取当前 revision 并校验；冲突返回 `CANVAS_REVISION_CONFLICT`。需要把 store 改为按画布写入并处理内存缓存失效。
  2. **变更集订阅**：客户端/进程轮询 `updated_at`/revision，收到他方变更后重新加载，再执行本地操作（类似 M23-B 的 5 秒轮询，但服务端也需感知）。
  3. **外部数据库**：PostgreSQL + 行锁/通知，接口不变。
- 决策（M23-D 已实现）：按行 CAS。每次保存只写 revision 变化的画布，SQLite 用 `UPDATE ... WHERE id = ? AND revision = ?`（新行用 INSERT，冲突即回滚整批）保证跨进程写不互相覆盖；冲突抛 `CanvasCasConflictError`，`CanvasStore` 重新加载权威行并返回 `CANVAS_REVISION_CONFLICT`。每个画布 RPC 在分发前调用 `syncFromPersistence()`，按 revision 采纳其他进程的更高版本并丢弃外部删除的行。
- 现状边界：本机 JSON 文件后端仍只支持单进程（无跨进程 CAS）；SQLite 多进程已支持写入冲突检测。客户端同步（M23-E）使用只读长轮询 `canvas.watch`：本地写入立即唤醒，外部进程变更由服务端每 1 秒检测；M30 新增需认证的 Server-Sent Events 流（`GET /hermod/events`），画布界面优先使用，同时保留 `canvas.watch` 作为兼容端点与回退；外部数据库仍未实现。

## 实时变更推送（M30）

- 决策：在现有认证 `/hermod` 路由上使用 Server-Sent Events（`GET /hermod/events?canvasId=<id>&since=<revision>`），而不是 WebSocket。revision 通知只是服务端→客户端单向推送，现有 cookie 认证（`connection.admit`）原样适用，且不引入新依赖。
- 语义：`CanvasService.subscribe()` 在 `since` 与当前 revision 不同时立即推送当前 revision，此后每次变化推送一次，载荷与 `canvas.watch` 一致。本地写入通过 `#emit` 立即唤醒订阅者；外部进程变更仍依赖 `watchIntervalMs`（默认 1 秒）的 `syncFromPersistence` 轮询。空闲流每 15 秒发送 `: ping` 注释；客户端断开或插件卸载会关闭订阅。`canvas.watch` 保留为兼容端点。
- 客户端（`dsh-hermod-canvas`）：通过 `fetch` 流读取 SSE；404/405/415/501 或非 SSE 媒体类型时回退到 `canvas.watch`；流结束或网络失败后 2 秒重试。离线编辑仍不在范围内。
- 验证：Heimdall 243 / Canvas 44 测试；真实 DSH 中页面只建立 1 条 `GET /hermod/events`、`canvas.watch` 调用 0 次，并在 29 ms 内同步 r19→r20，无控制台错误。

## 后续工作

1. 成员归属与权限（画布所有权、只读/编辑、actor 留痕）：待 DSH 支持多 principal 或自建成员 token。
2. 在 M30 SSE 推送之上支持离线编辑（如需双向流再引入 WebSocket 传输）；冲突策略沿用 revision CAS，客户端冲突时重新加载权威快照。
3. 诊断包中的后端信息：`runtime.storePath` 已包含路径，后续可增加 `backend: 'sqlite'` 与备份时间。
