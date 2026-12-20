[English](index.md) · [中文](index.zh.md) · [Français](index.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

<p align="center">
  <img src="portal/assets/hermod.jpeg" alt="Hermod logo" width="96" height="96">
</p>

# Hermod

**把电子、机械与固件放在一起设计，让每一步都有据可查。**

Hermod 是运行在 DeepSeek Harness（DSH）上的机电产品设计 Copilot。用自然语言描述产品需求，生成真实的原理图、PCB、STEP、外壳与固件工程，并在本机用真实 EDA / CAD / 构建工具检查。模型说“做完了”不算数：每个检查点都必须返回结构化、可查看的证据。

[10 分钟快速上手](guides/quickstart-10-minutes.zh.md){ .md-button .md-button--primary }
[本机安装](onboarding-local.zh.md){ .md-button }
[状态与边界](status.zh.md){ .md-button }

<div class="hermod-chips">
<span>DSH <strong>0.2.2-rc.5</strong></span>
<span>Node <strong>≥ 24.9</strong></span>
<span>KiCad <strong>10.0.8</strong></span>
<span>CadQuery <strong>2.8</strong></span>
<span>数据<strong>仅保存在本机</strong></span>
<span>预发布 <strong>0.2.0</strong></span>
</div>

Hermod 是**设计助手，而非专业 EDA/CAD 评审的替代品**。它不连接实时分销商或板厂 API，也不会下真实订单——采购与制造均为明确标注的本机模拟。

## 你可以做什么

- **从需求出发，而不是从空白文件开始。** 用自然语言描述产品，Hermod 会把它编译成结构化的设计规格：电源轨、功能块、接口、外壳包络、固件目标与明确的缺口。
- **生成真实产物。** 同一份规格可以产出 KiCad 原理图、适配外壳尺寸且通过 DRC 的双层 PCB，导出 STEP，生成带连接器开孔的开放顶外壳，并搭建 PlatformIO 固件工程，其引脚契约会与原理图交叉校验。
- **用真实工具检查。** KiCad ERC/DRC、CadQuery B-rep 容纳与干涉、线性 FEA 与热估算、固件清单与引脚映射、PlatformIO 构建——都返回带清晰错误码的结构化证据。
- **在画布上做决策。** 信息缺失或冲突时会生成决策卡：包含证据、结构化选项、下游影响、可选的知识库推荐与自由文本输入。重要信息不会被静默猜测。
- **看清各部分的关联。** 一个工程工作区同时呈现产品、域、功能卡与设计产物。点击 ERC/DRC 违规、干涉区域或制造问题，即可在原理图或 3D 几何中定位。
- **数据留在本机。** 画布、留痕、指标与诊断包都保存在自己的机器上。采购报价与板厂下单明确标注为模拟，不上传文件，也不会产生真实订单。

## 界面导览

<figure class="hermod-demo" markdown>
  <a href="portal/assets/ui/workspace.webp"><img width="1440" height="900" src="portal/assets/ui/workspace.webp" alt="Hermod 工作区：页头、六阶段镜头、工程图、导航与 Inspector"></a>
</figure>

*一个工作区承载整个产品：六阶段镜头、工程图、下一动作与 Inspector 共享同一选择。*

<div class="hermod-shots" markdown>
<figure markdown>
  <a href="portal/assets/ui/selection.webp"><img loading="lazy" width="1440" height="900" src="portal/assets/ui/selection.webp" alt="选型硬约束与候选抽屉"></a>
  <figcaption>选型硬约束与候选</figcaption>
</figure>
<figure markdown>
  <a href="portal/assets/ui/drawing.webp"><img loading="lazy" width="1440" height="900" src="portal/assets/ui/drawing.webp" alt="图纸生成与原理图预览"></a>
  <figcaption>图纸生成与原理图预览</figcaption>
</figure>
</div>

[深色模式](portal/assets/ui/dark.webp) · [390 px 手机布局](portal/assets/ui/mobile.webp)

<figure class="hermod-demo" markdown>
  <video autoplay loop muted playsinline controls width="960" height="600" src="portal/assets/hermod-flow.mp4" aria-label="Hermod 界面导览：工作区、选型、设计生成、图纸预览、搜索与深色模式"></video>
</figure>

*六步界面导览：下一动作、选型约束、设计规格、图纸预览、⌘K 搜索与深色模式。更早的六阶段门禁录屏见[六阶段演示](portal/assets/hermod-flow-m25.mp4)。*

## 一个工作区，六个检查点

| 检查点 | 你做什么 | Hermod 检查什么 |
| --- | --- | --- |
| 01 提案 | 描述需求与约束，查看建议功能树 | 必填字段、结构树、未决事项 |
| 02 选型 | 选择器件，设置硬约束，锁定主选型，添加替代料与报价 | 候选资格、锁定状态、BOM 完整性、模拟采购风险 |
| 03 电子 | 生成或打开原理图与 PCB，查看 ERC/DRC 证据 | 真实 KiCad ERC/DRC、BOM 与网表一致性 |
| 04 机械 | 用外壳与公差检查 STEP 装配 | B-rep 容纳与干涉、公差堆叠、FEA/热估算 |
| 05 跨域 | 连接卡片之间的电源与接口 | 端口方向/类型、电压、协议与功率预算 |
| 06 调试 | 记录症状，用实测证据确认，接受升级建议 | 固件清单与引脚映射、真实 PlatformIO 构建、留痕回流 |

画布是唯一事实源。每次修改都会递增 revision；修改已接受或已拒绝的提案会退回 `Draft`，确保决策与设计始终匹配。信息缺失不会直接硬报错，而是生成一张可以回答的决策卡。

## 生成一套完整的起始设计

输入诸如“室内温度监测仪，USB 5 V 供电，I2C 传感器，120 × 80 × 30 mm 外壳”的需求，设计标签可以从零帮你生成一套经过检查的起始设计：

1. **原理图**——电源输入、可选 3.3 V LDO、MCU、I2C 传感器/显示、上拉电阻与去耦电容，内嵌符号的 KiCad 文件经真实 ERC 校验。
2. **PCB**——按机械包络布局（连接器锚定板边，去耦电容紧邻 MCU/稳压器，总线通道按扇出排序），真实 DRC 通过，并显示 HPWL 与走线长度指标。
3. **STEP 与 3D**——从 KiCad 导出板件 STEP，渲染为真实三角网格；可在 3D 装配与 PCB 顶视间切换，定位干涉与 DRC 位置。
4. **外壳**——围绕板件生成开放顶外壳，包含壁、底板、支撑柱，以及按连接器描述自动定位的侧壁开孔。
5. **固件**——PlatformIO 工程含 `include/hermod_board.h`、按目标生成的 native / ESP-IDF / Arduino 模板，以及和原理图交叉校验的引脚契约；native 工程可在本地真实构建并运行。

## 快速开始

```sh
# 1. 检查本机环境（Node、DSH、KiCad、CadQuery、PlatformIO、存储）
node scripts/doctor.mjs

# 2. 生成 Hello Hermod 示例工程
node scripts/sample.mjs --to ~/hermod-sample

# 3. 启动 Hermod profile，并在侧栏打开画布
dsh --profile hermod
```

Hermod 作为个人本地 profile 运行。版本要求、npm 与本地 tarball 两种安装方式及平台说明见[本机安装指南](onboarding-local.zh.md)，首次体验可按[冷启动清单](cold-start-checklist.zh.md)逐步确认。

## 指南与故障排查

- [10 分钟快速上手](guides/quickstart-10-minutes.zh.md)——USB 温度传感器从需求到六个检查点。
- [环境传感节点](guides/environment-sensor-node.zh.md)——温湿度/气压/IMU、通风外壳与 native 帧输出。
- [USB 传感器设备](guides/usb-sensor-device.zh.md)——CDC/HID 描述符头文件、帧输出与本机验收。
- [制造包、DFM 与本地交付](guides/manufacturing-handoff.zh.md)——制造包、本地 SHA-256 清单与模拟板厂。
- [故障排查](troubleshooting.zh.md)——工具链、生成、门禁、固件、同步与恢复。

- [更新记录](changelog.zh.md)——发布说明与 0.1.0 以来的未发布变更。
- [模型工具参考](reference/tools.zh.md)与[画布 RPC 参考](reference/rpc.zh.md)——由插件源码自动生成。
- [术语表](glossary.zh.md)与[贡献指南](contributing.zh.md)——统一术语与贡献流程。
## 仓库一览

| 仓库 | 作用 |
| --- | --- |
| [dsh-hermod](https://github.com/Hermod-Engine/dsh-hermod) | 一键安装包：组合画布、编排、执行器与知识库，并提供 doctor、sample、install 与验收脚本 |
| [dsh-hermod-canvas](https://github.com/Hermod-Engine/dsh-hermod-canvas) | DSH Web 设计工作区：工程图、Inspector、原理图/3D/PCB 视图、决策、BOM、制造与调试面板 |
| [dsh-hermod-heimdall](https://github.com/Hermod-Engine/dsh-hermod-heimdall) | 编排层：阶段状态机、门禁证据、决策卡、revision 安全存储、设计生成与 RPC |
| [dsh-hermod-thor](https://github.com/Hermod-Engine/dsh-hermod-thor) | KiCad 电子工具链：ERC/DRC、原理图/PCB 生成、BOM、网表、STEP、图纸、制造包、DFM 与直流分析 |
| [dsh-hermod-magni](https://github.com/Hermod-Engine/dsh-hermod-magni) | CadQuery 机械工具链：B-rep 检查、外壳生成、网格、图纸、公差、FEA 与热估算 |
| [dsh-hermod-brokkr](https://github.com/Hermod-Engine/dsh-hermod-brokkr) | PlatformIO 固件工具链：工程生成、模板/头文件输出、探测与真实 `pio run` 构建 |
| [dsh-hermod-mimir](https://github.com/Hermod-Engine/dsh-hermod-mimir) | 本地器件候选池、知识推荐、留痕检索、晋升审核与采纳度量 |
| [dsh-hermod-kvasir](https://github.com/Hermod-Engine/dsh-hermod-kvasir) | 把决策、调试会话与执行器失败记录为本地留痕，供后续查看与晋升 |
| [.github](https://github.com/Hermod-Engine/.github) | 文档门户、安装与冷启动指南、发布说明与组织规范 |

## 数据与隐私

- 画布、留痕、指标与诊断包都保存在本机 DSH home 下。
- 供应商报价、制造报价与板厂下单均为确定性的本地模拟。
- 诊断包在本地生成，不会自动上传。
- 团队共享画布可选用本地 SQLite 数据库，通过 revision 安全地并发编辑。

## 状态与反馈

Hermod 目前处于预发布阶段。当前代码通过了完整的本地发布前回归：448 项自动化检查、真实 KiCad/CadQuery/PlatformIO 运行，以及在全新 profile 中生成全部产物并通过六个检查点的端到端流程。已验证内容与尚未达到量产级的边界见[状态与边界](status.zh.md)。

首次体验遇到问题？请附上诊断包提交反馈——[内测反馈](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml){ .md-button .md-button--primary }
