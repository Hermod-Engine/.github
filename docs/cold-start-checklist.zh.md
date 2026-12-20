# Hermod 冷启动检查清单

[English](cold-start-checklist.md) · [中文](cold-start-checklist.zh.md) · [Français](cold-start-checklist.fr.md) · [文档门户](https://hermod-engine.github.io/.github/)

> 预发布：`dsh-hermod@0.2.0` 及七个插件已发布到 npm；最新预发布构建也可从本地 tarball 安装。

第一次使用时按此清单逐项打勾，确认完整路径在你的机器上可用：安装 → 画布 → 需求到真实产物 → 检查 → 选型与制造 → 调试 → 诊断。如果某一步失败，请附上诊断包提交[内测反馈](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml)。

## A. 环境与安装

- [ ] Node.js 为 24 LTS 或更新版本（最低 24.9.0）
- [ ] `pnpm --version` 为 9.x，`dsh --version` 为 `0.2.2-rc.5`
- [ ] `kicad-cli --version` 可用（KiCad 10.0.8），或已通过 `KICAD_CLI_PATH` 指定
- [ ] `$HERMOD_PYTHON -I -c "import cadquery; print(cadquery.__version__)"` 输出 2.8
- [ ] `PLATFORMIO_PATH --version` 可用（可选，仅真实固件构建需要）
- [ ] `doctor.mjs` 没有 `FAIL`，每个 `WARN` 都有明确修复办法或是有意跳过
- [ ] 已通过 npm 安装（`dsh plugin add -w dsh-hermod@0.2.0`），或用 `install-beta.mjs` 从七个本地 tarball 安装
- [ ] `dsh --profile hermod` 启动后，左侧栏出现 Hermod

## B. 工作区与提案

- [ ] 新建画布后，工程图工作区出现产品节点
- [ ] 在需求表单填写名称、用途、约束与外壳尺寸，契约写回后 revision 增加
- [ ] 生成建议设计树（产品 → 域 → 功能卡 → 交付物）
- [ ] 刷新页面后画布、设计树与契约完整恢复
- [ ] 画布切换器显示有意义的标题并列出你的画布
- [ ] `⌘K` / `Ctrl+K` / `/` 搜索能找到卡片、选型与下一步动作，`Esc` 可清除

## C. 需求到真实产物

- [ ] 产品「设计生成」标签读取规格后显示功能块、电源轨、接口、固件与显式缺口
- [ ] 「生成原理图」写出真实 `.kicad_sch` 并运行 ERC，结果给出元件与网络数
- [ ] 「生成 PCB」生成适配外壳包络的板并运行 DRC，显示布局指标（HPWL、走线总长、布线通道）
- [ ] 「生成 STEP」导出板模型并记录路径与字节数
- [ ] 「生成外壳」围绕板生成开放顶外壳，按需添加连接器开孔，并报告内腔尺寸
- [ ] 「生成固件」创建含 `platformio.ini`、源码、`hermod.firmware.json` 与 `include/hermod_board.h` 的 PlatformIO 工程
- [ ] 固件检查对生成的原理图报告引脚契约结果（例如 `U2: 4/4 匹配`）
- [ ] 生成失败返回结构化错误码且不改变 revision
- [ ] 包络放不下时返回 `CANVAS_BOARD_ENVELOPE_TOO_SMALL`（或外壳对应错误）并给出所需尺寸

## D. 检查与证据

- [ ] 可以在画布上运行提案、选型、电子、机械、跨域与调试六个检查点
- [ ] 电子门禁运行真实 ERC 与 DRC，证据卡显示 PASS/FAIL、`library_version` 与错误码
- [ ] 机械门禁对板 STEP 与外壳内腔运行真实 B-rep 容纳检查
- [ ] 调试门禁运行真实 PlatformIO 构建并记录产物大小
- [ ] 短路板 DRC 失败并返回 `DRC_ERROR`，定位到相关焊盘与参考位号
- [ ] 3D / PCB 顶视视图渲染真实 STEP 网格，并标出干涉区域或 DRC 点
- [ ] 证据「定位」能跳转到原理图引脚、几何标注或 PCB 点
- [ ] 跨域检查能发现电压（`INTERFACE_VOLTAGE_MISMATCH`）、协议（`INTERFACE_PROTOCOL_MISMATCH`）、方向/类型冲突与电流超预算（`POWER_BUDGET_EXCEEDED`），并生成决策卡与 Critical 热点
- [ ] 可选 FEA/热阻失败只生成 Warning 热点；必填失败阻断并生成 Critical 热点
- [ ] 契约存在直流电源数据或机械公差时检查会执行并阻断失败；缺失时跳过

## E. 决策、选型与 BOM

- [ ] 必填字段缺失时生成带选项、推荐（有知识依据时）和自由输入的决策卡
- [ ] 解答决策后写回契约，画布回到 `Draft`
- [ ] 候选池覆盖内置选型类型（MCU、温度传感器、USB、外壳、固件等）
- [ ] 绑定主选型后 BOM 数量更新；硬约束会禁用不满足的候选
- [ ] 主选型锁定后无法替换，解锁后才能替换
- [ ] 添加替代料并设为主选型时会重新检查硬约束，原主选型回到替代料
- [ ] 「导出 CSV」生成包含 MPN、数量、引用卡片、替代料、报价、锁定、风险与约束问题的 BOM
- [ ] 模拟报价场景（正常、缺货、涨价、长交期、无报价）会更新库存与交期风险

## F. 制造与模拟下单

- [ ] 「生成制造包」产出 Gerber、钻孔与坐标文件，状态为 READY
- [ ] 删除包内任一文件后复查返回 `MANUFACTURING_FILE_MISSING` 且显示 BLOCKED
- [ ] DFM 显示板框闭合、可选拼板利用率与可选阻抗结果；规格问题会阻断就绪
- [ ] 「生成交付清单」列出 SHA-256，`transport=local`，不上传任何文件
- [ ] 模拟板厂报价随场景与数量变化；模拟下单返回 `SIM-…` 回执并持久化
- [ ] 制造包未就绪时报价或下单返回 `CANVAS_MANUFACTURING_NOT_READY`

## G. 调试、升级与知识

- [ ] 提交调试症状后高亮候选卡片
- [ ] 每条调试建议都需要实测证据才能通过
- [ ] 确认调试会话后本地写入一条 B 级留痕
- [ ] 升级提案生成决策卡；`apply` 写入升级/验收项，`defer` 生成 Warning 热点
- [ ] 已有主选型的卡片收到选型相关升级时，出现保留/切换/暂缓的选型复核
- [ ] 知识检索对 B 级留痕标记 `promotionRequired`；P 级永不进入推荐
- [ ] 「知识飞轮」面板展示只读的推荐采纳指标

## H. 数据、备份与反馈

- [ ] 「诊断包」按钮下载本地 JSON，包含快照、工作区、指标与留痕
- [ ] `$DSH_HOME` 中能找到你的画布存储（`.json` 或 `.sqlite`）、留痕与生成的设计
- [ ] 第二次写入后存在 `.bak` 画布副本（JSON 后端）
- [ ] 启用 SQLite 后端时迁移/备份脚本可用
- [ ] 已阅读[状态与边界](status.zh.md)，了解哪些数据是模拟的
- [ ] 提交失败时附上 `doctor --json`、脱敏后的诊断包、阶段、错误码与复现步骤
