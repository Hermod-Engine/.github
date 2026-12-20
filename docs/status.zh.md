# Hermod 状态与边界

[English](status.md) · [中文](status.zh.md) · [Français](status.fr.md) · [文档门户](https://hermod-engine.github.io/.github/)

> 预发布状态——**0.2.0** 已于 **2026-12-20** 发布（`v0.2.0` tag，npm latest）；0.2.0 的 npm 安装态回归于 **2026-12-20** 通过（0.1.0 基线验证于 2026-12-14）。`dsh-hermod@0.2.0` 及七个插件为当前预发布版本，也可从本地 tarball 构建安装。

本页说明今天能做什么、如何验证、哪些部分是模拟的，以及哪些范围暂不支持。

## 当前发布概览

| 项目 | 状态 |
| --- | --- |
| npm 发布 | `dsh-hermod@0.2.0` 与 7 个插件已发布到 npm（`latest` = 0.2.0，`v0.2.0` tag）；0.2.0 npm 安装态回归通过 |
| 自动化测试 | 8 个仓库共 **448** 项通过（Heimdall 254、Thor 45、Magni 21、Brokkr 22、Mimir 22、Kvasir 12、Canvas 44、Bundle 28） |
| 发布前回归 | 从 tarball 安装到全新 DSH profile；需求 → 原理图、PCB、STEP、外壳、固件；六个检查点全部以真实 ERC/DRC、B-rep 几何与 PlatformIO 构建通过 |
| 工具链检查 | `doctor` READY：Node 24/25、DSH `0.2.2-rc.5`、KiCad `10.0.8`、CadQuery `2.8`、PlatformIO `6.2` |
| 数据处理 | 全部保存在本机 `$DSH_HOME`，不上传，不发起网络订单 |

## 今天可以做什么

| 能力 | 验证方式 |
| --- | --- |
| 需求 → 设计规格 | 面向环境传感节点（温湿度、气压、IMU）与 USB 传感器设备（USB Type-C 连接器 + MCU D-/D+ 引脚、CDC/HID USB 描述符骨架与确定性 I²C 设备表）的确定性编译；不支持的能力变成明确的必填缺口，而不是猜测 |
| 生成原理图与 PCB | 生成真实 KiCad 文件并在生成时运行 ERC/DRC；包络感知网格布局、去耦电容与布局布线指标 |
| 生成 STEP 与外壳 | 真实板 STEP；CadQuery 开放顶外壳与连接器开孔，环境传感器附加确定性侧壁通风槽，可选平顶盖（计入包络高度，环境感知附确定性顶部通风槽）；B-rep 容纳检查按生成腔体通过 |
| 生成固件并构建 | PlatformIO 工程含引脚头文件、USB 描述符骨架（`HERMOD_USB_CLASS`/`HERMOD_USB_PRODUCT`）、I²C 设备表（`HERMOD_I2C_DEVICES`）、目标模板与稳定的 `hermod-frame@1` 输出协议；生成的 USB 描述符头文件包含 CDC 115200 8N1 line coding 与 64 字节 vendor-defined HID 报告描述符；native 构建输出确定性传感器帧并由验收脚本核对；引脚契约对照原理图网表校验 |
| 六个检查点 | 提案、选型、电子、机械、跨域与调试；返回带错误码与文件路径的结构化证据 |
| 选型、BOM、替代料与报价 | 20 个内置选型类型，支持硬约束与锁定；替代料可晋升为主选型；模拟供应商报价含五种场景 |
| 制造包 | Gerber、Excellon 钻孔与坐标文件；DFM 检查板框、拼板与 IPC-2141 微带阻抗；本地-only 交付清单与 SHA-256 |
| 模拟板厂流程 | 确定性报价与模拟下单回执（`SIM-…`），明确标注为模拟 |
| 决策与工作区 | 带推荐与风险热点的决策卡；单一工程图工作区、实时同步、搜索、历史以及跨画布对比/回放 |
| 调试与知识闭环 | 症状定位、实测证据确认、升级建议、选型复核、B 级留痕、人工审核晋升与推荐采纳指标 |
| 持久化与诊断 | 带 `.bak` 的 JSON 存储、可选 SQLite 存储与迁移/备份脚本、多进程按行 CAS、SSE 更新、带失败摘要的本地诊断包 |
| 升级安全 | 带 SHA-256 校验的 `backup-profile` / `restore-profile` 脚本、`doctor` 工具链版本偏差提示、三语错误码目录 |

## 已验证的安装路径

- **npm 路径**：全新 `web` profile `hermod-npm-020` → `dsh plugin add -w dsh-hermod@0.2.0` → `doctor` ready（10 pass / 0 warn）且 `validate-bundle` 无错误 → Web 应用加载 0 控制台错误 → 生成原理图、PCB、STEP、外壳与 native 固件，六个检查点全部以真实 ERC/DRC、B-rep 几何与 PlatformIO 构建通过（revision 20 `Proposed`、6 份报告、0 决策、0 热点、17 张卡）；重启后恢复 revision 20，`acceptance.mjs` 校验 3 帧 `hermod-frame@1`。
- **Tarball 路径**：八个本地包 → `install-beta.mjs` → 全新 profile → 从需求到产物全流程，六个检查点全部通过（revision 20 `Proposed`、6 份门禁报告、0 未决决策、0 热点）；界面加载 25 个节点且 0 控制台错误，SSE 正常。
- **示例路径**：`sample.mjs` 生成可通过 ERC/DRC、几何容纳与固件检查的 KiCad 原理图/板、STEP、固件清单与契约；`acceptance.mjs` 校验固件清单、可选构建/引脚结果、`hermod-frame@1` 协议与捕获的 native 帧（`--output`）。
- **CI**：每个仓库都有 Ubuntu、macOS、Windows 矩阵；npm 发布工作流使用 OIDC Trusted Publishing。

## 有意设计为模拟或手工的部分

- **器件数据**：候选池是本地种子数据，22 个器件覆盖全部 20 个内置选型类型；尚未接入实时分销商 API。真实采购前请自行核实库存、价格与生命周期。
- **供应商报价**：价格、库存、MOQ 与交期是五种场景的确定性模拟。
- **板厂报价与下单**：确定性模拟；Hermod **不发起网络请求、不上传文件、不产生真实订单**。
- **连接器包络**：开孔计算使用标称连接器外形。
- **FEA 与热阻检查**：软约束，分别为中等（线性静力梁）与低（一维热阻）置信度，不单独充当硬门禁。

## 已知边界

- **设计生成范围**：脚手架生成器面向一组聚焦能力——电源输入或 USB Type-C、可选 3.3 V 稳压、一个 MCU、I²C 传感器（温度、湿度、气压/环境、IMU）/显示、去耦、上拉与地。相机、电机、LoRa/蜂窝/以太网、工业总线与音频会报为必填缺口，而不是尝试生成。
- **布局**：包络感知网格布局是确定性脚手架，不是完整自动布线或高速布局引擎。
- **固件**：模板覆盖 `native`、ESP32/ESP32-S3 与 Arduino 目标；默认不暴露烧录与板载调试。
- **Windows**：单元测试与 CI 覆盖 Windows 路径；Windows 实机上的真实 KiCad/CadQuery 回归仍待完成。
- **协作**：共享使用单一认证身份——持有 DSH token 的人共享同一批画布；按用户授权需等待多 principal 支持。
- **存储并发**：SQLite 后端支持多进程按行 CAS 协调；JSON 后端为单进程。实时更新使用长连接 HTTP（SSE，长轮询回退），而非 WebSocket。
- **知识**：只有策展 S/A 条目与人工批准的晋升进入推荐；P 级永不进入。采纳指标只读。

## 隐私

画布、契约、留痕、指标、生成的设计与诊断包都保存在本机 `$DSH_HOME`。诊断包由浏览器本地生成，不会自动上传。分享前请检查并脱敏本机路径。

## 反馈

发现缺陷或缺失？请提交[内测反馈](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml)，附上 `doctor --json`、诊断包、阶段/检查名、错误码与复现步骤。另见[错误码与处理](errors.zh.md)、[本机安装](onboarding-local.zh.md)、[冷启动清单](cold-start-checklist.zh.md)与[文档门户](index.zh.md)。
