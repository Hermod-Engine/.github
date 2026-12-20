# 常见问题

[English](faq.md) · [中文](faq.zh.md) · [Français](faq.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

对人们最常问的问题的简短回答。底层机制见[如何工作](how-it-works.zh.md)，已验证范围见[状态与边界](status.zh.md)。

## Hermod 是什么？

Hermod 是运行在 DeepSeek Harness（DSH）内的机电设计 Copilot。你描述一个产品需求，它生成真实的 KiCad 原理图与 PCB、STEP 与外壳几何，以及 PlatformIO 固件工程——然后在任何东西离开你机器之前，用真实工具链（ERC、DRC、B-rep、构建）检查每一个产物。

## 它是免费、开源的？

Hermod 以 Apache-2.0 许可证发布，当前是 npm 上的预发布版本 `0.2.0`。它驱动的工具链（KiCad、CadQuery、PlatformIO）本身也是开源的。

## Hermod 会取代我的 EDA / CAD 工具吗？

不会。Hermod 使用 KiCad 和 CadQuery 作为底层工具，是**助手而非专业工程评审的替代品**。生成的产物是一个已验证的起点，量产前仍应由工程师评审。

## 我能相信模型说“做完了”吗？

不能——Hermod 也不信。模型的陈述绝不会被当作检查点结果。每一道门禁都运行真实、确定性的检查（KiCad ERC/DRC、CadQuery B-rep 容纳、PlatformIO 构建），并返回带 `passed`、`evidence`、`library_version` 与 `errors` 的结构化证据信封。见[如何工作](how-it-works.zh.md)。

## 我的数据会离开本机吗？

不会。画布、留痕、指标与诊断包都存放在你的本地 DSH home 目录下。Hermod 不执行网络请求、不上传文件、不下真实订单。诊断包在本地组装，绝不会自动上传。

## 供应商与板厂报价是真实的吗？

不是。元件数据是本地种子池，供应商报价、板厂报价与下单都是**确定性的本地模拟**，带明确标注的场景。它们用于风险建模与流程演练，不用于下真实订单。

## 我需要安装什么？

Node ≥ 24.9、DeepSeek Harness `0.2.2-rc.5`、KiCad `10.0.8`、CadQuery `2.8`，以及可选的 PlatformIO。`doctor` 脚本会检查每一个前置条件，并为缺失项打印修复命令。见[本机安装](onboarding-local.zh.md)。

## 支持哪些平台？

macOS、Linux 与 Windows。每个仓库都运行三平台 CI 矩阵，安装器与工具发现都是平台感知的（`kicad-cli` 定位、`python3` 与 `python`、Windows 下的 `pnpm.cmd`）。见[状态与边界](status.zh.md)。

## 如何报告问题或反馈？

使用 [beta 反馈模板](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml)并附上诊断包——它包含画布快照、工作区投影、指标与本地留痕，且不离开你的机器。常见第一步见[故障排查](troubleshooting.zh.md)。

## 我从哪里开始？

[10 分钟快速上手](guides/quickstart-10-minutes.zh.md)带你走完六个检查点。想深入了解机制，读[如何工作](how-it-works.zh.md)。
