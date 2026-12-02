# Hermod 组织级规范

本仓库保存跨仓库的工程规范、Issue/PR 模板与 CI 模板。

## 仓库地图

| 仓库 | 职责 | 当前状态 |
|---|---|---|
| `dsh-hermod` | 产品 Bundle 入口，组合各插件 | M6 完成 |
| `dsh-hermod-heimdall` | 编排、门禁、CCS 画布状态机与跨会话持久化 | M5-B 完成 |
| `dsh-hermod-thor` | 电子执行器（BOM、STEP、ERC/DRC、`hermodElectrical` 服务） | M7 完成 |
| `dsh-hermod-magni` | 机械执行器（AABB、CadQuery BRep、FEA/热、`hermodMechanical` 服务） | M7 完成 |
| `dsh-hermod-mimir` | 知识分档、结构化检索、S/A 推荐、B→P→A 晋升 | M5-A 完成 |
| `dsh-hermod-kvasir` | 事件回流、B 级留痕 | M4-B1 完成 |

## 工作区纪律

1. 根目录（多仓库工作区）禁止创建 `package.json` 或 `node_modules`。
2. 所有 `pnpm install` / 构建 / 测试在子仓库目录执行。
3. 子仓库之间只通过 `package.json` 依赖或 Cordis 事件通信，不跨仓库 import 源码。
4. DSH 平台包使用与目标 `dsh` 严格配套的版本；Hermod 自有包使用明确版本范围，禁止 `latest`。

## 跨插件事件契约

事件载荷是纯 JSON，发布方与消费方各自声明结构，不共享源码：

| 事件 | 发布方 | 消费方 | 关键字段 |
|---|---|---|---|
| `hermod/canvas-event` | Heimdall | Kvasir | `action`, `summary`, `canvas` |
| `hermod/executor-result` | Thor / Magni | Kvasir | `executor`, `tool`, `passed`, `errors`, `evidence` |

服务契约：

| 服务 | 提供方 | 消费方 | 方法 |
|---|---|---|---|
| `hermodKnowledge` | Mimir | Heimdall | `recommend({stage, field, options})` |
| `hermodElectrical` | Thor | Heimdall | `runErc` / `runDrc` / `exportStep` / `lintBom` |
| `hermodMechanical` | Magni | Heimdall | `geometryCheck` / `interferenceCheck` / `feaCheck` / `thermalCheck` |

Mimir 只使用策展 S/A 知识与**人工批准为 A** 的晋升条目推荐；Kvasir 的 B 级留痕仅供只读检索与晋升扫描，结果必须标记 `promotionRequired=true`。检索支持按 `stage` / `field` / `code` / `executor` / `tool` 的确定性过滤。B → P 由确定性阈值（出现次数 + 跨天数）决定并给出 low/medium/high 证据强度，P → A/Rejected 必须人工审核；**P 级永远不可推荐**。

执行器统一证据：

```json
{
  "passed": false,
  "tool": "thor_lint_bom",
  "library_version": "hermod-thor-bom-lint@0.1.0",
  "evidence": [{ "kind": "ruleset", "detail": "..." }],
  "errors": [{ "code": "MISSING_MPN", "message": "...", "refDes": "R1" }],
  "details": {}
}
```

## 提交信息规范

- 使用英文 Conventional Commits：`feat:`, `fix:`, `docs:`, `test:`, `chore:`, `refactor:`。
- 主题行不超过 72 字符，命令式语气。
- 正文说明动机、契约变化与验证方式。
- 涉及多仓库时，每个仓库单独提交，不混合无关改动。
- 除非用户明确要求，不自动执行 `git commit` / `git push`。

示例：

```text
feat(heimdall): add stage gate and CCS canvas state machine

Add the hermod_advance_stage tool with DSH-native schemas, canvas
lifecycle transitions, decision nodes, and risk hotspots.

Refs: Milestone 1
```

## 文档同步

每个里程碑结束前必须同步：

- 受影响仓库的 `README.md`；
- 工作区 `CLAUDE.md` 中过时或与平台事实冲突的契约描述；
- 跨仓库契约变更的下游清单（Thor/Magni/Mimir/Kvasir）。

## 门禁与验证

- LLM 的自然语言结论不构成通过依据。
- 执行器必须返回 `{ passed, evidence, library_version, errors }`。
- 每个新工具或决策节点必须附带最小可运行测试。
- 每个里程碑至少要有一条真实 DSH 启动验证，证明插件能被官方 Harness 加载；M3 额外要求一条跨插件事件链路验证。
