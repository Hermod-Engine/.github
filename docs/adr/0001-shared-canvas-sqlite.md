# ADR 0001: Shared canvas uses a SQLite server-side database

[English](0001-shared-canvas-sqlite.md) · [中文](0001-shared-canvas-sqlite.zh.md) · [Français](0001-shared-canvas-sqlite.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Pre-release: Hermod 0.1.0 is published on npm (`dsh-hermod@0.1.0` plus seven plugin packages); the beta can still install from local tarballs.

- Status: Accepted (2026-12-09)
- Decision maker: project lead (chose SQLite)
- Related milestone: M23-A

## Context

The canvas is currently persisted by Heimdall's `CanvasStore` as a single atomically written JSON file (`$DSH_HOME/hermod-canvases.json`). The DSH Web service is itself a local server, but the data is visible only to a single process and a single user:

- Multiple collaborators cannot share the same canvas;
- With repeated deployments/containerization, JSON files are hard to write concurrently and back up;
- Later we need per-user operation attribution, permissions and auditing.

The project lead has decided: **collaborative/shared canvases use a server-side database**, and specified **SQLite**.

## Decision

1. Heimdall introduces a pluggable `CanvasPersistence` interface; `CanvasStore` keeps the authoritative in-memory snapshot, revision CAS and state machine unchanged, and only delegates loading/saving to the backend.
2. Add `SqliteCanvasPersistence`, using Node's built-in `node:sqlite` (`DatabaseSync`), with no native compilation dependencies.
3. The default backend remains the local JSON file (`canvasBackend: 'file'`), preserving existing deployment and `.bak` backup behavior; shared deployments explicitly set:
   ```yaml
   canvasBackend: sqlite
   canvasDatabasePath: /var/lib/hermod/hermod-canvases.sqlite
   ```
4. Database schema (M23-A minimal set):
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
   - `snapshot` stores the complete `CanvasSnapshot` JSON, still defensively validated by `parseSnapshot`;
   - `revision/state/stage/updated_at` are duplicated as columns for later queries, indexes and auditing, without changing snapshot semantics;
   - Invalid JSON rows are skipped with a warning and do not overwrite the original data.

## Concurrency and consistency

- **Single server process assumption**: M23-A assumes one DSH service process holds the authoritative in-memory state; multiple operators access concurrently through the same process's RPC, and `CanvasStore`'s revision CAS continues to apply.
- Each change rewrites all canvas rows in a `BEGIN IMMEDIATE` transaction; WAL mode + `busy_timeout=5000` guarantee read consistency.
- Initialization failure (file is not SQLite, path not writable) throws `CANVAS_STORE_INVALID`; the plugin catches it, **disables persistence for this session and degrades to in-memory mode**, and does not overwrite the unknown file.
- Multi-process write coordination (for example, two DSH instances sharing the same database) is out of scope for this ADR and listed as future work; it will require per-row CAS or server-side locks rather than full rewrites.

## Security

- The database file lives on the server (default `$DSH_HOME/hermod-canvases.sqlite`) and does not enter canvases, contracts, diagnostics bundles or Git.
- Existing `/hermod/*` routes continue to reuse `connection.admit` authentication; the database itself stores no supplier/board-house credentials.
- File permissions follow the DSH_HOME deployment policy; for shared deployments, restrict the directory to read/write by the service account.

## Migration and downgrade

- Local file mode remains the default; existing JSON keeps working without migration.
- After switching to SQLite, the first startup creates an empty database; to import old canvases, use the export/import tooling provided later (M23-C); this ADR performs no implicit migration.
- In SQLite mode, `hermod-canvases.json.bak` is not written; crash safety is guaranteed by transactions and WAL. For online backups, use `VACUUM INTO` (script provided later).

## Alternatives

- **PostgreSQL**: stronger concurrency and operations, but requires an extra service and credentials; the user explicitly chose SQLite. The interface remains generic, and a Postgres implementation can be added later.
- **better-sqlite3**: mature API, but requires native compilation, making cross-platform CI expensive; `node:sqlite` is available in the Node ≥24.9 required by DSH.
- **Keep using JSON files**: cannot meet sharing/concurrency and auditing needs; retained only as the default local mode.

## Identity and authorization (M23-B decision)

The current DSH 0.2.2-rc.5 `PrincipalMap` has only one identity, `owner`; `connection.admit` can distinguish authenticated/unauthenticated but cannot distinguish individual members. The project lead decided to start with **single-identity sharing**:

- All browsers holding the DSH startup token/cookie are treated as the same `owner` and share the same SQLite canvas;
- Multiple clients discover revision changes by polling `canvas.list` and reload automatically (5-second interval, paused when the page is hidden);
- Actor attribution, member allowlists and read-only/edit permissions are deferred until DSH supports multiple principals or self-built member tokens.

## Migration and backup (M23-C)

- `dsh-hermod-heimdall/scripts/migrate-store.mjs`: imports `hermod-canvases@1` JSON into SQLite. `--dry-run` only reports and does not create the database; a non-empty target requires `--force`; each entry is validated with `parseSnapshot`, invalid entries are skipped and listed; after writing, it re-reads and compares each canvas (including revision and the complete snapshot), and only succeeds with `verified=true`. The source JSON is not modified.
- `dsh-hermod-heimdall/scripts/backup-store.mjs`: uses `VACUUM INTO` to produce a consistent snapshot, reads back the backup and compares each canvas; an existing target requires `--force`; no network access, no upload.
- Normal `save` changed to **upsert only, never delete** unseen canvases, so two writers do not clear each other's rows; `replaceAll` is used only by the migration tool. (The previous full rewrite would delete rows added by other processes when the database is shared across processes.)

## Multi-process write coordination assessment

- Current state: `CanvasStore`'s revision CAS is completed in memory; SQLite only guarantees single-transaction atomicity. When two DSH processes share one database, editing the same canvas is last-writer-wins, and `CANVAS_REVISION_CONFLICT` is not triggered.
- Candidate approaches:
  1. **Per-row CAS**: `UPDATE ... WHERE id = ? AND revision = ?`, reading the current revision from the database before writing and validating it; conflicts return `CANVAS_REVISION_CONFLICT`. Requires changing the store to per-canvas writes and handling in-memory cache invalidation.
  2. **Change-set subscription**: clients/processes poll `updated_at`/revision, reload after receiving another party's change, then perform the local operation (similar to M23-B's 5-second polling, but the server must also perceive changes).
  3. **External database**: PostgreSQL + row locks/notifications, interface unchanged.
- Decision (implemented in M23-D): per-row CAS. Each save writes only canvases whose revision changed; SQLite uses `UPDATE ... WHERE id = ? AND revision = ?` (INSERT for new rows; a conflict rolls back the whole batch) to ensure cross-process writes do not overwrite each other; a conflict throws `CanvasCasConflictError`, and `CanvasStore` reloads the authoritative rows and returns `CANVAS_REVISION_CONFLICT`. Before dispatching, every canvas RPC calls `syncFromPersistence()`, adopting other processes' higher revisions by revision and dropping externally deleted rows.
- Current boundaries: the local JSON file backend still supports only a single process (no cross-process CAS); SQLite multi-process now supports write-conflict detection. Client sync (M23-E) uses read-only long polling `canvas.watch`: local writes wake immediately, external process changes are detected by the server every 1 second; M30 adds an authenticated Server-Sent Events stream (`GET /hermod/events`) that the canvas UI prefers, keeping `canvas.watch` as a compatibility endpoint and fallback; external databases remain unimplemented.

## Real-time change push (M30)

- Decision: use Server-Sent Events on the existing authenticated `/hermod` route (`GET /hermod/events?canvasId=<id>&since=<revision>`) rather than WebSocket. Revision notification is server→client only, the existing cookie authentication (`connection.admit`) applies unchanged, and no new dependency is needed.
- Semantics: `CanvasService.subscribe()` delivers the current revision immediately when it differs from `since`, then once per change with the same payload as `canvas.watch`. Local writes wake subscribers through `#emit`; external process changes still rely on the `watchIntervalMs` (default 1 second) `syncFromPersistence` poll. Idle streams send a `: ping` comment every 15 seconds; client disconnect or plugin disposal closes the subscription. `canvas.watch` stays as a compatibility endpoint.
- Client (`dsh-hermod-canvas`): the SSE stream is read with `fetch` streaming; 404/405/415/501 or a non-SSE media type falls back to `canvas.watch`; stream end or network failure retries after 2 seconds. Offline editing remains out of scope.
- Verification: Heimdall 243 / Canvas 44 tests; in real DSH the page opened one `GET /hermod/events` with 0 `canvas.watch` calls and synchronized r19→r20 in 29 ms, with no console errors.

## Future work

1. Member attribution and permissions (canvas ownership, read-only/edit, actor traces): pending DSH support for multiple principals or self-built member tokens.
2. Offline editing on top of the M30 SSE stream (WebSocket transport if bidirectional streams become necessary); the conflict strategy follows revision CAS, and clients reload the authoritative snapshot on conflict.
3. Backend information in the diagnostics bundle: `runtime.storePath` already includes the path; `backend: 'sqlite'` and backup time can be added later.
