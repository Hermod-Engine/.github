# Hermod 组织级规范

本仓库保存跨仓库的工程规范、Issue/PR 模板与 CI 模板。

## 仓库地图

| 仓库 | 职责 | 当前状态 |
|---|---|---|
| `dsh-hermod` | 产品 Bundle 入口，组合各插件 | M1 完成 |
| `dsh-hermod-heimdall` | 编排、门禁、CCS 画布状态机 | M1 完成 |
| `dsh-hermod-thor` | 电子执行器（KiCad Python 工具链） | M2 完成 |
| `dsh-hermod-magni` | 机械执行器（CadQuery/FreeCAD） | 未开始 |
| `dsh-hermod-mimir` | 知识分档、检索、推荐 | 未开始 |
| `dsh-hermod-kvasir` | 事件回流、B 级留痕 | 未开始 |

## 工作区纪律

1. 根目录（多仓库工作区）禁止创建 `package.json` 或 `node_modules`。
2. 所有 `pnpm install` / 构建 / 测试在子仓库目录执行。
3. 子仓库之间只通过 `package.json` 依赖版本引用，不跨仓库 import 源码。
4. DSH 平台包使用与目标 `dsh` 严格配套的版本；Hermod 自有包使用明确版本范围，禁止 `latest`。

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
- 至少要有一条真实 DSH 启动验证，证明插件能被官方 Harness 加载。
