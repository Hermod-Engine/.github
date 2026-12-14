<p align="center"><img src="docs/portal/assets/hermod.jpeg" alt="Hermod logo" width="96" height="96"></p>

# Hermod 组织级规范

[English](README.md) · [中文](README.zh.md) · [Français](README.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> 预发布：Hermod 0.1.0 已发布到 npm（`dsh-hermod@0.1.0` 及七个插件包）；内测仍可通过本地 tarball 安装。

本仓库保存跨仓库的工程规范、Issue/PR 模板、CI 模板、文档工具与冷启动内测门户。

## 架构总览

[![Hermod 设计闭环](docs/diagrams/global-loop.zh.svg)](docs/diagrams/global-loop.zh.svg)

*六个确定性门禁把提案推进为经过验证的电子、机械与固件设计，并留下本地可审计的证据。*

[![Hermod 运行时架构](docs/diagrams/runtime-architecture.zh.svg)](docs/diagrams/runtime-architecture.zh.svg)

*画布、Heimdall、Python 执行器与本地知识飞轮通过认证 JSON-RPC 连接。*

## 冷启动内测门户

- [组织主页](profile/README.zh.md)（GitHub Organization profile）（[English](profile/README.md) · [Français](profile/README.fr.md)）
- [门户（MkDocs）](docs/index.zh.md)：M26 界面导览 GIF 与旧六阶段录屏、闭环、仓库地图、冷启动工具包、状态与限制（[English](docs/index.md) · [Français](docs/index.fr.md)）；已发布在 <https://hermod-engine.github.io/.github/>
- [本机安装指南](docs/onboarding-local.zh.md)：版本锚点、tarball、`install-beta`、doctor、示例工程（[English](docs/onboarding-local.md) · [Français](docs/onboarding-local.fr.md)）
- [冷启动检查清单](docs/cold-start-checklist.zh.md)：逐项验收安装 → 画布 → 门禁 → 图纸 → 调试 → 诊断（[English](docs/cold-start-checklist.md) · [Français](docs/cold-start-checklist.fr.md)）
- [状态与已知限制](docs/status.zh.md)：里程碑、测试数、真实 DSH 验证与边界（[English](docs/status.md) · [Français](docs/status.fr.md)）
- [内测反馈模板](ISSUE_TEMPLATE/beta-feedback.yml)：要求 doctor JSON、诊断包与复现步骤
- `.github/workflows/pages.yml`：用 `mkdocs.yml` 构建并发布组织门户站点（<https://hermod-engine.github.io/.github/>）

## 仓库地图

| 仓库 | 职责 | 当前状态 |
|---|---|---|
| `dsh-hermod` | 产品 Bundle 入口；doctor / install-beta / sample / acceptance 冷启动脚本与示例工程 | M23 完成 |
| `dsh-hermod-heimdall` | 编排、门禁、CCS 画布状态机、跨域一致性、BOM/替代料、升级后选型复核、固件门禁、诊断包、SQLite 持久化与实时同步 | M23 完成 |
| `dsh-hermod-thor` | 电子执行器（原理图/PCB/BOM/网表、STEP、ERC/DRC、制造包/DFM、DC 分析、`hermodElectrical` 服务） | M21 完成 |
| `dsh-hermod-magni` | 机械执行器（AABB、BRep、STEP 网格、FEA/热、公差、工程图、`hermodMechanical` 服务） | M21 完成 |
| `dsh-hermod-brokkr` | 固件执行器（PlatformIO 探针与 `pio run` 构建证据、`hermodFirmware` 服务） | M22 完成 |
| `dsh-hermod-mimir` | 知识分档、结构化检索、S/A 推荐、B→P→A 晋升、推荐度量、模拟供应商报价、20 类选型候选池 | M22 完成 |
| `dsh-hermod-kvasir` | 事件回流、B 级留痕、画布澄清/调试/固件留痕 | M22 完成 |
| `dsh-hermod-canvas` | DSH Web 工程图画布（证据↔几何定位、选型/BOM/报价、跨域决策、图纸、调试、选型复核、诊断包、知识面板） | M23 完成 |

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
| `hermodCanvas` | Heimdall | 同进程 / Web UI | `list` / `get` / `workspace` / `diagnostics` / `open` / `revise` / `answer` / `gate` / `mesh` / `schematic` / `drawings.*` / `selection.*` / `bom.*` / `debug.*` / `firmware.check`（认证路由 `/hermod`） |
| `hermodElectrical` | Thor | Heimdall | `runErc` / `runDrc` / `exportStep` / `exportBom` / `exportNetlist` / `lintBom` |
| `hermodMechanical` | Magni | Heimdall | `geometryCheck` / `interferenceCheck` / `feaCheck` / `thermalCheck` / `exportMesh` |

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

架构图可复现：`scripts/diagrams/generate.py` 重新生成全部 30 张图，
`scripts/check-docs.py` 在工作区根目录校验三语结构与相对链接。
用法见 `scripts/README.md`。

## 门禁与验证

- LLM 的自然语言结论不构成通过依据。
- 执行器必须返回 `{ passed, evidence, library_version, errors }`。
- 每个新工具或决策节点必须附带最小可运行测试。
- 每个里程碑至少要有一条真实 DSH 启动验证，证明插件能被官方 Harness 加载；M3 额外要求一条跨插件事件链路验证。

## 冷启动数据边界

- 所有画布、契约、调试记录、指标与知识文件保存在测试者本机 `$DSH_HOME`。
- 指标写入 `hermod-metrics.jsonl`（5 MB 轮转），画布每次持久化前刷新 `.bak`。
- 诊断包由浏览器本地生成，Hermod 不上传；分享前由测试者自行检查与脱敏。
- 候选池为本地种子数据，库存/价格未同步实时供应商 API，绑定前需人工核对。

## 打包与 CI

每个代码仓库在 `.github/workflows/ci.yml` 中复用同一套门禁：

| 仓库类型 | 步骤 |
|---|---|
| 插件仓库（Heimdall / Thor / Magni / Mimir / Kvasir） | `pnpm install --frozen-lockfile` → `typecheck` → `test` → `build` → `npm pack` → 上传 `.tgz` |
| Bundle 仓库（`dsh-hermod`） | `npm run validate` → `npm pack` → 上传 `.tgz` |

- 运行环境：Ubuntu + Node.js 24（≥24.9）+ pnpm 9；KiCad / CadQuery 相关测试在工具链缺失时自动跳过，确定性单测照常执行。
- 每个工作流先执行确定性工件检查：`git ls-files` 中出现 `.DS_Store` 或 `node_modules/` 即失败，守住工作区纪律。
- 发布门禁只接受确定性规则：Bundle 的 `validate-bundle.mjs` 校验 patch 挂载、依赖版本范围与 `files[]` 内容，禁止 `latest` / `*` / `workspace:`。
- 每个插件的 `prepack` 会先执行 `pnpm build`，因此打包制品始终包含最新 `lib/`；Thor/Magni 的 `scripts/` 与 Mimir 的 `knowledge/` 随包发布。
- 组织级复用模板：`workflow-templates/dsh-plugin-ci.yml` 与 `workflow-templates/dsh-bundle-ci.yml`（含对应的 `.properties.json`）。
- 发布前必须做一次安装态验证：`npm pack` → `dsh plugin add` 装进全新 profile → 以 Bundle 的 `cordis.patch.yml` 启动并跑通 ERC/DRC、BOM、网表、STEP 几何；CI 只覆盖到打包，registry 解析需在发布流程中单独确认。
