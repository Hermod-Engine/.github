# 更新记录

[English](changelog.md) · [中文](changelog.zh.md) · [Français](changelog.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Hermod 各包（`dsh-hermod` 及其七个插件）的发布说明。`0.2.0`（2026-12-20）是当前预发布版本；`0.1.0`（2026-12-14）是首次公开发布。

## [Unreleased]

### 修复

- **`doctor` profile 选择**——多个 profile 依赖 `dsh-hermod` 时优先选择已安装 Bundle 版本最高者，其次最新 manifest，并支持 `--profile <name>` / `DSH_PROFILE`。
- **`doctor` PlatformIO 探测**——在操作系统用户主目录下查找 `~/.platformio/penv`，不再使用 `DSH_HOME`，未设置 `PLATFORMIO_PATH` 且不在 PATH 时也能正确发现。

## [0.2.0] - 2026-12-20

### 新增

- **画布实时更新**——认证 SSE 端点 `GET /hermod/events`，每个客户端保持一个持久订阅；`canvas.watch` 长轮询保留为回退（`M30`）。
- **外壳连接器开孔**——板件回报标称连接器包络；`magni_generate_enclosure` 切出侧壁开孔并校验重叠与越界（`M31`）。
- **连接感知 PCB 布局与去耦**——生成的原理图/板包含去耦电容；包络感知布局按加权网表距离、连接器锚定与总线通道排序，并返回 HPWL/走线长度指标（`M32`）。
- **固件模板与引脚契约**——生成的 PlatformIO 工程含 `include/hermod_board.h`、native/ESP-IDF/Arduino 模板以及对照原理图网表校验的引脚契约（`M33`）。
- **Beta 加固**——带 SHA-256 清单的 profile 备份/恢复、`doctor` 工具链版本偏差警告、诊断 `summary` 与环境标记、三语错误码目录与真实工具链 CI 工作流（`M34-A`）。
- **环境与 USB 传感生成深度**——气压/IMU 功能块、USB 数据接口识别、USB Type-C 连接器与 D-/D+ 布线、固件契约中的 USB 引脚（`M35-A`）。
- **USB CDC/HID 描述符支持**——描述符 class/product 元数据、`include/hermod_usb_descriptor.h`（CDC 115200 8N1 line coding 或 33 字节 vendor-defined 64 字节 HID 报告描述符）以及模板中的描述符摘要（`M35-B`、`M36-D`）。
- **固件 I²C 设备表**——带地址的确定性 I²C 设备表、设备打印与确定性传感器采样帧（`M36-A`）。
- **外壳通风槽**——环境感知需求派生确定性侧壁通风槽阵列，由 Magni 切出并回报（`M36-B`）。
- **可选外壳顶盖**——需求提及 lid/cover/顶盖时派生 2 mm 平顶盖 STEP，顶盖厚度计入包络高度，外壳生成记录顶盖路径、字节与体积（`M36-E`）；环境感知顶盖会切出确定性顶部通风槽（`M36-F`）。
- **固件帧协议**——每个 tick 输出 `hermod-frame@1` 行，含 `seq`、`usb`、带引号的 `product` 与 `kind=value` 采样；`acceptance.mjs` 校验协议与捕获的 native 输出（`--output`）（`M36-C`）。
- **任务型指南与故障排查**——三语快速上手、环境节点、USB 传感器设备与制造交付指南，以及覆盖工具链、生成、门禁、固件、同步与恢复的故障排查页。

### 变更

- 生成的板连接器描述包含 USB 连接器；6 引脚器件网格间距收紧。
- 原理图网表导出归一化根页 `/` 前缀（如 `/GND` → `GND`）。
- 固件生成器配置 USB 时输出 6 个文件（新增描述符头文件），否则 5 个。
- `acceptance.mjs` Schema 升级为 `hermod-acceptance@0.2.0`，新增帧协议与输出校验。
- 文档门禁（`check-docs.py`）现在强制三语错误码全覆盖、状态/门户测试计数一致，以及指南/故障排查三语同构。

### 修复

- native 固件输出与验收检查现在会在帧缺失、格式错误或与清单不一致时明确报错。
- 外壳通风槽冲突会返回结构化错误（`ENCLOSURE_VENT_OVERLAP`、`ENCLOSURE_VENT_OUT_OF_BOUNDS`），不写 STEP 文件。

## [0.1.0] - 2026-12-14

`dsh-hermod` 与七个插件（`thor`、`magni`、`mimir`、`kvasir`、`brokkr`、`canvas`、`heimdall`）首次公开发布。

- 六阶段设计门禁闭环，带结构化证据、CCS 决策卡与风险热点。
- 需求 → 设计规格 → 真实 KiCad 原理图/PCB/STEP、CadQuery 外壳、PlatformIO 固件工程；模拟供应商/板厂流程；本地-only 数据与诊断。
- 工程图工作区（原理图/3D/PCB 视图）、选型/BOM 硬约束、调试回流、共享 SQLite 画布存储与三语文档门户。
