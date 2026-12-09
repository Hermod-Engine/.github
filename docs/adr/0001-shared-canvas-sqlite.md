# ADR 0001: 共享画布使用 SQLite 服务端数据库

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

## 后续工作

1. M23-B：按用户归属与成员权限（画布所有权、只读/编辑），写操作携带 actor。
2. M23-C：JSON → SQLite 迁移/导出、`VACUUM INTO` 备份脚本、诊断包中的后端信息。
3. 多进程/多实例写协调：行级 CAS 与变更集订阅（WebSocket/SSE）。
4. 冲突策略与离线编辑：沿用 revision CAS，客户端冲突时重新加载权威快照。
