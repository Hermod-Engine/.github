# 贡献指南

[English](contributing.md) · [中文](contributing.zh.md) · [Français](contributing.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

本指南覆盖 Hermod 工作区的日常贡献流程：本地环境、架构纪律、新增工具或契约字段、测试、三语文档与提交/发布规范。提交贡献即表示变更沿用 Apache-2.0 许可。

## 工作区结构

在一个工作区目录中并排放置九个仓库。不要在根目录创建 `package.json` 或 `node_modules`；所有安装、构建和测试都在所属子仓库内执行。

| 仓库 | 职责 | 服务/工具前缀 |
| --- | --- | --- |
| `dsh-hermod` | Bundle 入口：patch 声明、`doctor`、`sample`、`install-beta`、`acceptance`、备份/恢复脚本 | — |
| `dsh-hermod-heimdall` | 编排：阶段、门禁、CCS 决策、画布服务、设计规格、RPC/SSE 桥 | `hermod_*` |
| `dsh-hermod-thor` | 电子执行器：KiCad 生成、ERC/DRC、BOM/网表/STEP/图纸、制造包、DFM、DC 分析 | `thor_*` |
| `dsh-hermod-magni` | 机械执行器：B-rep 检查、外壳、网格、图纸、公差、FEA/热分析 | `magni_*` |
| `dsh-hermod-brokkr` | 固件执行器：PlatformIO 探测、工程生成与 `pio run` | `brokkr_*` |
| `dsh-hermod-mimir` | 知识：候选池、推荐、留痕检索、晋升与采纳统计 | `mimir_*` |
| `dsh-hermod-kvasir` | 回流：从画布/执行器事件生成 B 级留痕 | `kvasir_*` |
| `dsh-hermod-canvas` | DSH Web 设计工作区客户端 | — |
| `.github` | 组织文档/门户、工作流模板、文档与发布检查脚本 | — |

## 本地开发

要求：Node.js ≥ 24.9.0、pnpm 9、Python 3.12+（本机 3.14 可用），可选 KiCad 10.0.8、CadQuery 2.8 venv 与 PlatformIO 6.x。DSH 运行时锁定 `0.2.2-rc.5` 与配套的 `@deepseek-ai/dsh-tools@0.2.2-rc.5`。

```bash
# 在每个插件仓库内
cd dsh-hermod-heimdall
pnpm install
pnpm typecheck
pnpm test
pnpm build

# Bundle 检查
cd ../dsh-hermod
pnpm test
pnpm validate

# 文档门禁（工作区根目录或 .github）
python3 .github/scripts/check-docs.py --root .
python3 .github/scripts/generate_reference.py --root . --check
```

真实工具链环境覆盖：`HERMOD_PYTHON`（CadQuery Python）、`KICAD_CLI_PATH`、`PLATFORMIO_PATH`；Magni 测试支持 `MAGNI_TEST_PYTHON`。缺少 KiCad/CadQuery 时测试跳过或返回 `KICAD_MISSING`/`CADQUERY_MISSING`，不得伪造通过。

## 架构纪律

1. **语言边界**——TypeScript 负责插件生命周期、Schema、状态与 I/O；所有重计算（KiCad 解析/生成、几何、FEA、固件分析）放在各执行器 `scripts/` 的 Python 中。
2. **子进程生命周期**——外部工具以 `child_process.spawn`（argv 数组、不拼 shell）调用，经 `ctx.effect()` 管理并响应 `exec.signal`；Python 脚本在 stdout 输出单个 JSON 对象。
3. **门禁优先证据**——执行器返回 `{ passed, evidence, library_version, errors, details }`；Heimdall 门禁调用真实检查；服务缺失返回结构化错误（`evidence_unavailable`、`CANVAS_*_UNAVAILABLE`），绝不静默通过。
4. **DSH 原生 Schema**——模型可见工具使用 `defineTool` 与原生 `ParameterSchemaSpec`/`ValueSchemaSpec`；插件配置使用 Schemastery，不使用 Zod 或 `any`。
5. **确定性**——生成文件、ID、报价与测试必须确定性；断言中不要包含真实时间戳（注入 `now`）。
6. **本地-only**——不自动上传、不产生真实订单；诊断与备份保留在本机。

## 新增模型工具

1. 在仓库 `src/tools.ts` 用 `defineTool` 添加/扩展定义，包含原生参数 Schema、输出 Schema/render 与 `exec.signal` 处理。
2. 把计算放进 `scripts/` 下的 Python 脚本（按需复用 `scripts/toolchain.py`），JSON 输入/输出。
3. 对接服务（`src/service.ts`）与插件注册/index，保持工具数量与测试一致。
4. 添加 vitest 用例覆盖成功与结构化失败路径（Schema 校验、缺工具、非法输入）。
5. 能力变化时更新仓库三语 README，重新生成参考文档（`generate_reference.py`），运行 `check-docs.py`，并给出英文提交信息。

## 修改契约或画布 Schema

若改动 `CanvasSnapshot`、契约 Schema 或设计规格输出：

1. 更新 Heimdall 类型、`parseSnapshot` 持久化校验与迁移/兼容处理。
2. 列出并同步所有下游使用者：Thor/Magni/Brokkr 请求类型、workspace 投影、Canvas 客户端类型/UI、Mimir/Kvasir 事件与 refs 映射。
3. 补充持久化往返、非法条目拒绝与新门禁行为的回归测试。
4. 同步三语的[术语表](glossary.zh.md)、[错误码目录](errors.zh.md)、指南与自动生成的参考页。

## 文档规则

- 英文为主（`README.md`、`page.md`）；中文为 `*.zh.md`，法文为 `*.fr.md`。每个文件顶部包含语言栏与门户链接。
- 三语标题、代码块与标识符保持一致；`check-docs.py` 校验语言栏、兄弟文件、链接、JSON 片段语法、需求示例字段、文档引用的脚本路径、MkDocs 导航覆盖与中/法翻译键、错误码覆盖、测试计数一致性、指南/故障排查/术语表/贡献指南三语同构，以及参考页与源码一致。
- 图表用 `scripts/diagrams/generate.py`、参考页用 `scripts/generate_reference.py` 生成，不要手改生成产物。
- 插件新增的错误码必须写入 `docs/errors.{md,zh,fr.md}`，否则文档门禁失败。

## 提交规范

使用 Conventional Commits：祈使句主题不超过 50 字符，空行后正文每行不超过 72 字符，说明做了什么与为什么；AI 协助时附 `Co-Authored-By:` 尾注。

```text
feat(firmware): emit hermod-frame@1 protocol

- Define HERMOD_FRAME_PROTOCOL in hermod_board.h
- Emit one HERMOD_FRAME v1 line per tick in templates

Co-Authored-By: Claude Code <noreply@anthropic.com>
```

常用类型：`feat`、`fix`、`docs`、`test`、`ci`、`refactor`、`chore`。不要提交密钥、`.env`、npm token 或本地 `.pio`/`.venv` 产物；不要强推共享分支或绕过评审。

## 测试与 CI

- 每个仓库在 Ubuntu/macOS/Windows CI 矩阵中执行 `install → typecheck → test → build` 并打包 tarball；Bundle 额外执行测试与 `validate-bundle`。
- 真实工具链工作流（`real-toolchain.yml`、`windows-real-toolchain.yml`）验证 KiCad/CadQuery/PlatformIO 与全新 profile 安装；按周/手动触发，需安装对应工具的 runner。
- 本地完整回归：依次运行各仓库命令，再运行 `python3 .github/scripts/check-docs.py --root .`。

## 发布

发布步骤、Trusted Publisher 配置与 tag 顺序见[发布](releasing.zh.md)。打 tag 前更新[更新记录](changelog.zh.md)的 `Unreleased`，发布时移入新版本。`v*` tag 通过 OIDC 发布并附带 provenance，仓库中不保存 npm token。

## 问题与反馈

请通过[内测反馈](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml)或讨论提出建议。安全或隐私问题请私下联系组织维护者，不要发在公开 issue。
