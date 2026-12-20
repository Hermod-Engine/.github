<p align="center"><img src="assets/hermod.jpeg" alt="Hermod logo" width="96" height="96"></p>

# Hermod

[English](README.md) · [中文](README.zh.md) · [Français](README.fr.md) · [文档门户](https://hermod-engine.github.io/.github/)

> 预发布：`dsh-hermod@0.2.0` 及七个插件已发布到 npm。

**Hermod 在 DeepSeek Harness（DSH）中把产品需求变成经过验证的机电设计。** 描述你想做的东西，Hermod 会编译设计规格，生成真实 KiCad 原理图与 PCB、STEP 模型与外壳以及 PlatformIO 固件，并在每一步运行确定性检查。

[![Hermod 设计闭环](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/global-loop.zh.svg)](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/global-loop.zh.svg)

[![Hermod 运行时架构](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/runtime-architecture.zh.svg)](https://raw.githubusercontent.com/Hermod-Engine/.github/main/docs/diagrams/runtime-architecture.zh.svg)

## 不同之处

- **用证据说话。** ERC/DRC、B-rep 几何、外壳、公差、热阻与 FEA 都返回带文件路径与错误码的结构化证据。
- **一张工程图画布。** 产品、域、功能卡、交付物、决策与风险集中在同一画布，支持实时同步与 revision 安全写入。
- **默认本地运行。** 画布、留痕、生成的设计与诊断包保存在本机 `$DSH_HOME`，不会上传。

## 试一试

```sh
dsh --profile hermod --from-default-profile web --dump-config
dsh plugin --profile hermod add -w dsh-hermod@0.2.0
dsh --profile hermod
```

- [文档门户](https://hermod-engine.github.io/.github/)
- [本机安装](https://github.com/Hermod-Engine/.github/blob/main/docs/onboarding-local.zh.md)
- [冷启动清单](https://github.com/Hermod-Engine/.github/blob/main/docs/cold-start-checklist.zh.md)
- [状态与边界](https://github.com/Hermod-Engine/.github/blob/main/docs/status.zh.md)
- [提交内测反馈](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml)
- [可安装 Bundle](https://github.com/Hermod-Engine/dsh-hermod) · [画布](https://github.com/Hermod-Engine/dsh-hermod-canvas) · [编排](https://github.com/Hermod-Engine/dsh-hermod-heimdall) · [电子](https://github.com/Hermod-Engine/dsh-hermod-thor) · [机械](https://github.com/Hermod-Engine/dsh-hermod-magni) · [固件](https://github.com/Hermod-Engine/dsh-hermod-brokkr) · [知识](https://github.com/Hermod-Engine/dsh-hermod-mimir) · [留痕](https://github.com/Hermod-Engine/dsh-hermod-kvasir)

**版本锚点**：DSH `0.2.2-rc.5` · Node 24（≥24.9）· KiCad `10.0.8` · CadQuery `2.8` · PlatformIO 6.x（可选）· pnpm 9。
