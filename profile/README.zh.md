<p align="center"><img src="assets/hermod.jpeg" alt="Hermod logo" width="96" height="96"></p>

# Hermod

[English](README.md) · [中文](README.zh.md) · [Français](README.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> 预发布：Hermod 0.1.0 已发布到 npm（`dsh-hermod@0.1.0` 及七个插件包）；内测仍可通过本地 tarball 安装。

**面向机械电子产品的全链路设计 Copilot。** 基于 DSH（DeepSeek Harness），把「提案 → 选型 → 电子设计 → 机械设计 → 跨域校验 → 调试回流」做成一个有确定性门禁的闭环。

```text
提案 ──► 选型 ──► 电子设计 ──► 机械设计 ──► 跨域校验 ──► 调试回流
  │        │          │             │             │            │
  └────────┴──────────┴── Heimdall 门禁 ──────────┴────────────┘
                         Thor / Magni 执行器
                         Mimir 知识飞轮 ◄── Kvasir 留痕
```

## 架构总览

[![Hermod 设计闭环](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/global-loop.zh.svg)](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/global-loop.zh.svg)

*六个确定性门禁把提案推进为经过验证的电子、机械与固件设计，并留下本地可审计的证据。*

[![Hermod 运行时架构](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/runtime-architecture.zh.svg)](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/runtime-architecture.zh.svg)

*画布、Heimdall、Python 执行器与本地知识飞轮通过认证 JSON-RPC 连接。*

## 为什么是 Hermod

- **门禁优先**：LLM 说“做完了”不算数；ERC、DRC、STEP 几何、FEA/热、BOM 完整性都由执行器返回结构化证据。
- **跨域闭环**：电子图纸与机械装配共用同一份画布契约，干涉、引脚、网络与证据能互相定位。
- **知识飞轮**：Kvasir 只写 B 级留痕，Mimir 用确定性阈值晋升，人工批准为 A 后才进入推荐；P 级永不推荐。
- **画布即事实**：决策、风险热点、选型、图纸、调试都附着在同一张工程图上，所有写操作有 revision CAS。

## 仓库

| 仓库 | 职责 |
|---|---|
| [dsh-hermod](https://github.com/Hermod-Engine/dsh-hermod) | 产品 Bundle 入口、安装/自检/示例脚本 |
| [dsh-hermod-heimdall](https://github.com/Hermod-Engine/dsh-hermod-heimdall) | 设计阶段状态机、门禁、CCS 决策与画布服务 |
| [dsh-hermod-thor](https://github.com/Hermod-Engine/dsh-hermod-thor) | 电子执行器：KiCad 原理图/PCB、ERC/DRC、BOM、网表、STEP |
| [dsh-hermod-magni](https://github.com/Hermod-Engine/dsh-hermod-magni) | 机械执行器：CadQuery/OCP 几何、干涉、网格、FEA/热、机械图 |
| [dsh-hermod-brokkr](https://github.com/Hermod-Engine/dsh-hermod-brokkr) | 固件执行器：PlatformIO 探测与 `pio run` 构建证据 |
| [dsh-hermod-mimir](https://github.com/Hermod-Engine/dsh-hermod-mimir) | 知识分档、S/A 推荐、B → P → A 晋升门禁、候选池 |
| [dsh-hermod-kvasir](https://github.com/Hermod-Engine/dsh-hermod-kvasir) | 调试回流与留痕压缩（症状 → 根因 → 对策） |
| [dsh-hermod-canvas](https://github.com/Hermod-Engine/dsh-hermod-canvas) | DSH Web 工程图画布与证据/几何联动 |
| [.github](https://github.com/Hermod-Engine/.github) | 组织规范、CI 模板、门户与内测指南 |

## 冷启动内测

当前为 **M24 内部测试版**（每个人本机 DSH profile，数据留在本机）。

- [内测门户](https://hermod-engine.github.io/.github/)（[源码](https://github.com/Hermod-Engine/.github/blob/main/docs/index.zh.md)）· [本机安装指南](https://github.com/Hermod-Engine/.github/blob/main/docs/onboarding-local.zh.md) · [冷启动检查清单](https://github.com/Hermod-Engine/.github/blob/main/docs/cold-start-checklist.zh.md) · [状态与已知限制](https://github.com/Hermod-Engine/.github/blob/main/docs/status.zh.md)
- 预检：`node scripts/doctor.mjs`（Node、DSH、KiCad、CadQuery、DSH_HOME、画布存储、磁盘）
- 示例：`node scripts/sample.mjs` 生成可跑通电子/机械/固件检查的 Hello Hermod 工程
- 诊断：画布顶部「诊断包」导出一个本地 JSON，反馈时附上即可
- 反馈：[提交内测反馈](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml)

**版本锚点**：DSH `0.2.2-rc.5` · Node 24（≥24.9） · KiCad `10.0.8` · CadQuery `2.8` · pnpm 9。

## 工程纪律

- LLM 结论不构成通过依据；执行器必须返回 `{ passed, evidence, library_version, errors }`。
- Node 只负责 DSH 插件生命周期与 I/O，重计算全部在 Python `scripts/`。
- 子进程由 `ctx.effect()` 管理；外部工具缺失时返回结构化错误，绝不伪造证据。
- 跨仓库只通过版本化依赖与 Cordis 服务/事件通信，不跨仓库 import 源码。
