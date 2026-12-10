[English](index.md) · [中文](index.zh.md) · [Français](index.fr.md)

<p align="center">
  <img src="portal/assets/hermod.jpeg" alt="Hermod logo" width="96" height="96">
</p>

# Hermod

**把机械电子产品设计变成可验证的闭环。**

从提案、选型、电子设计与机械设计，到跨域校验与调试回流——每一步都由确定性门禁守护。LLM 说"做完了"不算数：ERC、DRC、STEP 几何、固件清单与引脚映射都必须给出结构化证据。

[本机安装指南](onboarding-local.zh.md){ .md-button .md-button--primary }
[冷启动清单](cold-start-checklist.zh.md){ .md-button }
[状态与边界](status.zh.md){ .md-button }

<div class="hermod-chips">
<span>DSH <strong>0.2.2-rc.5</strong></span>
<span>Node <strong>≥ 24.9</strong></span>
<span>KiCad <strong>10.0.8</strong></span>
<span>CadQuery <strong>2.8</strong></span>
<span>数据 <strong>仅本地</strong></span>
<span>预发布 <strong>0.1.0</strong></span>
</div>

## 当前界面（M26）

<figure class="hermod-demo" markdown>
  <a href="portal/assets/ui/workspace.png"><img src="portal/assets/ui/workspace.png" alt="Hermod M26 工作区：品牌页头、编号阶段镜头、工程图、导航与 Inspector"></a>
</figure>

*M26 精密仪器式工作区：GitHub 组织徽标锚定页头，六阶段镜头带编号，卡片、产物、决策与风险共享同一张工程图。*

<div class="hermod-shots" markdown>
<figure markdown>
  <a href="portal/assets/ui/selection.png"><img src="portal/assets/ui/selection.png" alt="选型硬约束与候选抽屉"></a>
  <figcaption>选型硬约束与候选抽屉</figcaption>
</figure>
<figure markdown>
  <a href="portal/assets/ui/drawing.png"><img src="portal/assets/ui/drawing.png" alt="图纸生成与原理图预览"></a>
  <figcaption>图纸生成与原理图预览</figcaption>
</figure>
</div>

[深色模式](portal/assets/ui/dark.png) · [390 px 手机布局](portal/assets/ui/mobile.png)

## 演示：一条闭环，六道门禁（M25 录制）

<figure class="hermod-demo" markdown>
  <img src="portal/assets/hermod-flow.gif" alt="在本机 DSH 中录制的 Hermod 六阶段演示">
</figure>

*该录屏早于 M26，展示的是上一版界面；上方截图对应当前 UI。*

*在本机 DSH 0.2.2-rc.5 + 真实 KiCad 10.0.8 / CadQuery 2.8 环境中录制：提案 → 选型 → 电子设计 → 机械设计 → 跨域校验 → 调试回流。*

1. **提案** — 填写需求表单，生成确定性 17 卡 / 10 边的功能树。
2. **选型** — 门禁阻断时生成 CCS 决策节点；解答后把 `components` 与 `powerBudget` 写回契约。
3. **电子设计** — `thor_run_erc` 与 `thor_run_drc` 在示例 KiCad 工程上通过，证据卡展示执行器与库版本。
4. **机械设计** — `magni_geometry_check` 通过 BRep 容纳检查，3D 抽屉渲染真实 STEP 网格。
5. **跨域校验** — 接口方向/类型/电压/协议与功率预算检查通过；每次通过都会自动推进为 Proposed。
6. **调试回流** — 固件清单与引脚检查通过；画布最终 0 未决决策、0 失败检查。

关键帧：[需求表单](portal/assets/demo/01-requirement-form.png) · [决策节点](portal/assets/demo/03-sourcing-gate-blocked.png) · [原理图违规定位](portal/assets/demo/09-schematic-view.png) · [3D STEP 视图](portal/assets/demo/11-geometry-view.png) · [最终工作区](portal/assets/demo/07-gate-debug.png)。

## 一条闭环，六道门禁

| 阶段 | 门禁 | 必须提供的证据 |
| --- | --- | --- |
| 01 提案 | 提案门禁 | `title`、`useCase`、`constraints`；确定性功能树 |
| 02 选型 | 选型 / BOM | `components`、`powerBudget`、硬约束资格、锁定的主选型 |
| 03 电子设计 | Thor ERC / DRC | ERC 与 DRC 报告、BOM、网表、制造包、DFM 预检 |
| 04 机械设计 | Magni 几何 | BRep 容纳、干涉、公差、FEA / 热阻置信度 |
| 05 跨域校验 | 接口 / 电源 | 方向、类型、电压、协议与功率预算一致性 |
| 06 调试回流 | Brokkr / Kvasir | 固件清单与引脚映射、构建证据、B 级留痕 |

画布是唯一事实来源。每次写入都带 revision CAS；任何变更都会把画布打回 `Draft` 并重跑门禁。信息缺失不会直接硬失败：Heimdall 会生成带证据、选项、下游影响与可选 Mimir 推荐的 CCS 决策节点。

## 快速开始

```sh
# 1. 本机预检（Node、DSH、KiCad、CadQuery、PlatformIO、存储）
node node_modules/dsh-hermod/scripts/doctor.mjs

# 2. 生成示例工程
node node_modules/dsh-hermod/scripts/sample.mjs

# 3. 启动 beta profile
dsh --profile hermod
```

每位测试者使用独立的本地 profile；画布、调试留痕与指标只保存在本机，绝不上传。版本锚点见[本机安装指南](onboarding-local.zh.md)，首次运行路径见[冷启动清单](cold-start-checklist.zh.md)。

## 组织仓库地图

| 仓库 | 职责 |
| --- | --- |
| [dsh-hermod](https://github.com/Hermod-Engine/dsh-hermod) | Bundle 入口：`cordis.patch.yml`、doctor / sample / install-beta / acceptance |
| [dsh-hermod-heimdall](https://github.com/Hermod-Engine/dsh-hermod-heimdall) | 阶段状态机、契约门禁、CCS 决策、画布服务与持久化 |
| [dsh-hermod-thor](https://github.com/Hermod-Engine/dsh-hermod-thor) | KiCad 原理图 / PCB、ERC / DRC、BOM、网表、STEP 与图纸 |
| [dsh-hermod-magni](https://github.com/Hermod-Engine/dsh-hermod-magni) | CadQuery / OCP 几何、干涉、网格、FEA / 热阻与图纸 |
| [dsh-hermod-brokkr](https://github.com/Hermod-Engine/dsh-hermod-brokkr) | PlatformIO 探测、`pio run` 构建证据与固件产物 |
| [dsh-hermod-mimir](https://github.com/Hermod-Engine/dsh-hermod-mimir) | S/A 推荐、候选池、B → P → A 晋升门禁与结构化检索 |
| [dsh-hermod-kvasir](https://github.com/Hermod-Engine/dsh-hermod-kvasir) | 把调试事件压缩为 B 级留痕；只读，永不参与推荐 |
| [dsh-hermod-canvas](https://github.com/Hermod-Engine/dsh-hermod-canvas) | 工程图画布、证据 ↔ 几何联动、选型、BOM、调试与图纸工作流 |
| [.github](https://github.com/Hermod-Engine/.github) | 组织规范、CI 模板、本门户、beta 指南与反馈模板 |

## 状态与边界

**已验证**

- 八个仓库 411 个确定性测试全绿（macOS 与 Linux 实机）；`validate-bundle` 通过。
- 真实 KiCad 10.0.8 与 CadQuery 2.8：ERC/DRC、BOM、网表、STEP 几何、制造包、DFM、图纸与固件构建。
- SQLite 共享画布支持按行 CAS、跨进程同步与长轮询更新；JSON 文件后端仍为默认。
- M25-A 把结构化需求编译为确定性设计规格：功能块、选型类型、电源轨、接口、机械包络、固件目标、产物计划与显式缺口。
- M25-B 经 Thor 把规格物化为真实 KiCad 原理图，用 `kicad-cli sch erc` 校验并把 `schematicPath` 写回画布；产品 Inspector 提供设计规格与生成流程。
- M25-C 把同一规格物化为确定性双层 KiCad PCB（脚手架布局与简化布线），用 `kicad-cli pcb drc` 校验并写回 `boardPath`；Inspector 可生成 PCB，workspace 派生其就绪度。
- M25-D 经 Thor 把该板导出为 STEP，写回绝对 `stepPath`，将 STEP 产物标为 ready，并让现有机械门禁经 `magni_geometry_check` 消费；Inspector 可生成 STEP 并显示路径与字节数。
- M25-E 让生成的 PCB 适配设计规格的机械包络：确定性网格、4 mm 外壳间隙、居中到原点，`design.board` 记录 placement/行列数，无法容纳时返回 `CANVAS_BOARD_ENVELOPE_TOO_SMALL` 而不是产出放不下的板。
- M25-F 用 CadQuery 在需求包络内围绕板 STEP 生成真实开放顶外壳（2 mm 壁、底板与四个支撑），把腔体写入 `contract.enclosure` 供现有机械门禁使用；外壳放不下时返回 `CANVAS_ENCLOSURE_ENVELOPE_TOO_SMALL`。
- M25-G 从设计规格生成确定性 PlatformIO 固件工程、校验清单，把 `firmwarePath`/`firmwareBuild` 写回画布，并让现有 Brokkr 门禁产出真实固件；native 规格可离线构建（实测 33,432 B program）。
- M25-H 在安装态单画布闭环：需求 → 原理图 → PCB → STEP → 外壳 → 固件，六阶段门禁以真实 ERC/DRC、BRep 容纳与 PlatformIO 构建全部通过；发布检查同样通过（411 个测试、`validate-bundle`、`doctor`、八个 `npm pack --dry-run`）。
- M26 围绕 GitHub 组织徽标与精密仪器视觉系统重构整体画布 UI：明暗主题共享 token、编号六阶段镜头、遥测摘要、标题栏式图节点、搜索对话框与紧凑度量抽屉，并在 1440 / 900 / 390 px 验证响应式布局。

**已知限制**

- 生成的原理图是确定性脚手架，不是数据手册级电路；PCB、STEP 与固件产物尚未由规格生成，具体 MPN/引脚映射仍来自选型。
- 制造报价与下单是确定性模拟；不上传任何文件，不产生真实订单。
- 供应商报价与候选池是本地/模拟数据；采购前需人工核验。
- FEA 与热阻是带置信度分档的软约束，不能单独充当硬门禁。
- Windows 由单元测试与 CI 矩阵覆盖，尚未在真实 Windows 实机上回归。
- 包尚未发布到 npm；beta 通过本地 tarball 安装。

里程碑历史与完整边界见[状态页](status.zh.md)。

## 反馈

首次运行卡住了？把证据发给我们——诊断包仅保存在本地，从不上传。

[提交 beta 反馈](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml){ .md-button .md-button--primary }
[本机安装](onboarding-local.zh.md){ .md-button }
