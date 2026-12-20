<p align="center"><img src="docs/portal/assets/hermod.jpeg" alt="Hermod logo" width="96" height="96"></p>

# Hermod —— 从产品想法到经过验证的设计

[English](README.md) · [中文](README.zh.md) · [Français](README.fr.md) · [文档门户](https://hermod-engine.github.io/.github/)

> 预发布：`dsh-hermod@0.2.0` 及七个插件已发布到 npm；最新预发布构建也可从本地 tarball 安装。

Hermod 是运行在 DeepSeek Harness（DSH）中的机电产品设计 Copilot。描述一个产品，Hermod 会把想法变成设计规格、真实的 KiCad 原理图与 PCB、STEP 模型与外壳以及 PlatformIO 固件，并用确定性工具逐步检查，明确指出还需要你做哪些决定。

## 你可以用它做什么

- **把需求变成真实产物。** 填写产品需求，Hermod 编译出设计规格，再生成原理图、PCB、STEP、外壳与固件文件，全部保存在本地工作区。
- **在打样前发现问题。** 真实 ERC/DRC、B-rep 干涉与外壳检查、供电预算、直流压降、公差、热阻与 FEA 检查都会返回带文件路径和错误码的结构化证据。
- **一眼看清整个设计。** 单一工程图工作区把产品、域、功能卡与交付物放在同一张图上，决策、风险、证据与下一步动作挂在对应节点上。
- **让设计主动询问缺失信息。** 缺失或冲突的字段会变成带选项、推荐与自由输入的决策卡，并随设计过程留下记录。
- **推进到制造环节。** BOM 汇总与完整性检查、器件硬约束、替代料、模拟供应商报价、Gerber/钻孔/坐标包、DFM 预检与模拟板厂下单流程。
- **调试与持续改进。** 记录症状、定位受影响卡片、收集实测证据，把确认的发现转为升级建议与选型复核——全部在本地完成，并经过晋升门禁才会成为可复用知识。

## 架构一览

[![Hermod 设计闭环](docs/diagrams/global-loop.zh.svg)](docs/diagrams/global-loop.zh.svg)

*六个确定性检查点把提案推进为电子、机械、固件与跨域验证，并留下本地可审计证据。*

[![Hermod 运行时架构](docs/diagrams/runtime-architecture.zh.svg)](docs/diagrams/runtime-architecture.zh.svg)

*画布、编排层、Python 执行器与本地知识飞轮通过认证 JSON-RPC 与实时画布更新连接。*

## 从这里开始

- [文档门户](docs/index.zh.md) — 界面导览、截图、演示录屏与产品概览
- [本机安装指南](docs/onboarding-local.zh.md) — 工具准备、npm 或 tarball 安装、第一个设计、常见问题
- [冷启动清单](docs/cold-start-checklist.zh.md) — 从安装到诊断包的完整验收路径
- [状态与边界](docs/status.zh.md) — 已验证能力、模拟部分与暂不支持的范围
- [内测反馈](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml) — 附上 `doctor --json` 与诊断包
- [组织主页](profile/README.zh.md) — Hermod 的简短公开介绍

## 仓库

| 仓库 | 提供什么 |
|---|---|
| [dsh-hermod](https://github.com/Hermod-Engine/dsh-hermod) | 可安装 Bundle，以及预检（`doctor`）、安装器、示例工程与验收脚本 |
| [dsh-hermod-heimdall](https://github.com/Hermod-Engine/dsh-hermod-heimdall) | 设计流程编排、检查点、决策卡、工作区投影、持久化与实时同步 |
| [dsh-hermod-thor](https://github.com/Hermod-Engine/dsh-hermod-thor) | 电子执行器：原理图与 PCB 生成、ERC/DRC、BOM、网表、STEP、制造包与直流分析 |
| [dsh-hermod-magni](https://github.com/Hermod-Engine/dsh-hermod-magni) | 机械执行器：B-rep 几何与干涉检查、外壳生成、网格、FEA、热阻、公差与图纸 |
| [dsh-hermod-brokkr](https://github.com/Hermod-Engine/dsh-hermod-brokkr) | 固件执行器：PlatformIO 工程生成、清单/引脚检查与真实构建 |
| [dsh-hermod-mimir](https://github.com/Hermod-Engine/dsh-hermod-mimir) | 知识库：候选池、推荐、留痕检索、晋升审核与模拟供应商报价 |
| [dsh-hermod-kvasir](https://github.com/Hermod-Engine/dsh-hermod-kvasir) | 本地留痕：决策、检查点、调试与执行器结果 |
| [dsh-hermod-canvas](https://github.com/Hermod-Engine/dsh-hermod-canvas) | Web 画布：工程图工作区、选型与 BOM、证据视图、图纸、调试与知识面板 |

## 可信来自结构

Hermod 不会把模型的“已完成”当作证明。每项检查都通过确定性门禁调用真实工具，并返回结构化证据：`passed`、`evidence`、`library_version` 与 `errors`。工具缺失时会明确报错（`KICAD_MISSING`、`CADQUERY_MISSING`、`PIO_MISSING`），而不是伪造通过。

重计算放在调用 KiCad、CadQuery 与 PlatformIO 的 Python 脚本中；Node 负责 DSH 插件生命周期、状态与 I/O。画布写入带 revision 校验，多个会话不会静默互相覆盖。

## 数据留在本机

画布、契约、留痕、指标、生成的设计与诊断包都保存在本机 `$DSH_HOME` 下，Hermod 不会上传。在配置真实适配器之前，供应商报价、板厂下单与器件数据会明确标注为模拟或手工数据。分享诊断包前请自行检查并脱敏。

## 参与与维护

- [本机安装指南](docs/onboarding-local.zh.md)与[发布指南](docs/releasing.zh.md)覆盖开发与发布流程。
- 架构图可在工作区根目录运行 `python3 .github/scripts/diagrams/generate.py` 重新生成，并与三语文档一起由 `python3 .github/scripts/check-docs.py` 校验。见 [scripts/README.md](scripts/README.md)。
- 插件与 Bundle 的 CI 模板位于 [workflow-templates/](workflow-templates/)；[docs/status.zh.md](docs/status.zh.md) 汇总已验证行为与边界。
