# 错误码与处理建议

[English](errors.md) · [中文](errors.zh.md) · [Français](errors.fr.md) · [文档门户](https://hermod-engine.github.io/.github/)

Hermod 始终返回结构化错误码，而不是静默通过或失败。可在此目录查询错误码含义与下一步处理。错误码会出现在证据卡、决策卡、风险热点、脚本输出与诊断包中。

## 工具链与环境

| 错误码 | 含义 | 处理建议 |
| --- | --- | --- |
| `KICAD_MISSING` | 未找到 `kicad-cli`。 | 安装 KiCad 10.0.8 或设置 `KICAD_CLI_PATH`，用 `kicad-cli --version` 与 `doctor` 确认。 |
| `CADQUERY_MISSING` | Python 解释器无法导入 CadQuery。 | 在 venv 中安装 `cadquery==2.8.0`，并让 `HERMOD_PYTHON` 指向该解释器。 |
| `PIO_MISSING` | 未找到 PlatformIO（`pio`）。 | 安装 PlatformIO Core 并设置 `PLATFORMIO_PATH`；没有它仍可生成固件工程。 |
| `CANVAS_DESIGN_UNAVAILABLE` | 设计生成所需的执行器服务未挂载。 | 检查相关 Hermod 插件是否安装、profile 是否正确加载 Bundle。 |
| `CANVAS_DESIGN_GENERATION_FAILED` | 所请求的产物无法生成。 | 查看结果中的结构化明细/错误，修复输入或工具问题后重试。 |
| `CANVAS_STORE_INVALID` | 画布存储文件损坏。 | 不要覆盖它；从 `.bak` 或经校验的备份恢复（`restore-profile`）。 |

## 画布状态、决策与 revision

| 错误码 | 含义 | 处理建议 |
| --- | --- | --- |
| `CANVAS_NOT_FOUND` | 画布 ID 不存在。 | 重新加载画布列表并选择已有画布。 |
| `CANVAS_REVISION_CONFLICT` | 另一个会话先修改了画布。 | 界面会重载最新 revision；确认最新状态后重试操作。 |
| `CANVAS_INVALID_TRANSITION` / `CANVAS_INVALID_STATE` | 当前状态不允许该生命周期变更。 | 刷新画布；已接受/已拒绝的画布被修改时会自动回到 `Draft`。 |
| `CANVAS_DECISION_NOT_FOUND` / `CANVAS_DECISION_INVALID` | 决策卡不存在或解答不完整。 | 选择给出的选项或填写自由文本；若已被其他会话解答请重载。 |
| `CANVAS_INVALID_INPUT` | 请求字段值非法（例如未知场景）。 | 使用界面或文档中提供的取值。 |
| `CANVAS_TREE_INVALID` | 设计树或引用的卡片无效。 | 重新生成建议设计树或重新加载画布快照。 |

## 设计生成

| 错误码 | 含义 | 处理建议 |
| --- | --- | --- |
| `DESIGN_REQUIREMENT_MISSING` | 没有可编译的产品需求。 | 先填写产品需求。 |
| `CANVAS_DESIGN_INCOMPLETE` | 规格存在必填缺口。 | 处理列出的缺口（不支持的能力会报告为缺口，而不是猜测）。 |
| `CANVAS_BOARD_ENVELOPE_TOO_SMALL` / `BOARD_ENVELOPE_TOO_SMALL` | PCB 放不进外壳包络。 | 增大包络；错误会给出所需的最小宽深。 |
| `CANVAS_STEP_GENERATION_FAILED` | 从板导出 STEP 失败。 | 确认 `boardPath` 存在且 `kicad-cli` 可用后重试。 |
| `CANVAS_ENCLOSURE_ENVELOPE_TOO_SMALL` / `ENCLOSURE_ENVELOPE_TOO_SMALL` | 外壳超出包络。 | 增大包络；错误会给出所需尺寸。 |
| `CANVAS_FIRMWARE_GENERATION_FAILED` / `FIRMWARE_TARGET_UNSUPPORTED` / `FIRMWARE_LANGUAGE_UNSUPPORTED` | 固件工程生成失败，或目标/语言不受支持。 | 使用受支持的目标/语言组合，或查看返回信息。 |
| `FIRMWARE_SCHEMATIC_MISSING` | 固件清单声明了引脚，但契约没有原理图。 | 先生成或补充原理图，再生成/检查固件。 |
| `FIRMWARE_PIN_NET_MISMATCH` / `FIRMWARE_PIN_MISSING` / `FIRMWARE_MCU_MISSING` / `FIRMWARE_PIN_DUPLICATE` | 固件引脚契约与原理图不一致。 | 重新从原理图生成固件，或修正 `hermod.firmware.json` 的引脚声明。 |

## 电子、机械与跨域检查

| 错误码 | 含义 | 处理建议 |
| --- | --- | --- |
| `ERC_ERROR` / `DRC_ERROR` / `DRC_UNCONNECTED` | KiCad 报告 ERC/DRC 错误或未连接项。 | 打开证据卡，定位高亮的引脚/焊盘，修正电路或 PCB 后重跑门禁。 |
| `MISSING_MPN` / BOM 检查问题 | BOM 行缺少必填字段或存在重复。 | 补全器件选型或修正 BOM 行。 |
| `RAIL_OVERCURRENT` / `LOAD_UNDERVOLTAGE` / `LOAD_OVERVOLTAGE` / `RAIL_COLLAPSE` | 直流电源分析发现电源轨超预算或负载电压超出窗口。 | 调整供电能力、负载电流或电源轨电压后重跑检查。 |
| `INTERFACE_DIRECTION_MISMATCH` / `INTERFACE_KIND_MISMATCH` / `INTERFACE_PROTOCOL_MISMATCH` | 相连端口在方向、类型或协议上不一致。 | 解答生成的跨域决策，或修改端口/选型。 |
| `INTERFACE_VOLTAGE_MISMATCH` / `POWER_BUDGET_EXCEEDED` | 供电电压与目标不符，或峰值电流超过能力。 | 调整上下游选型、增加适配器，或解答决策卡。 |
| `OUT_OF_ENCLOSURE` / `COMPONENT_OVERLAP` / `INVALID_GEOMETRY` | 板/器件在外壳内放不下或发生干涉。 | 按当前板重新生成外壳，或调整器件/包络。 |
| `ENCLOSURE_OPENING_OVERLAP` / `ENCLOSURE_CONNECTOR_OUTSIDE_BOARD` / `ENCLOSURE_OPENING_OUT_OF_BOUNDS` | 连接器开孔互相冲突或超出壁面。 | 重新生成板使连接器位于板边，再重新生成外壳。 |
| `TOLERANCE_STACK_EXCEEDS_REQUIREMENT` | 最坏情况公差堆叠不满足需求。 | 收紧尺寸/公差或放宽需求；RSS 仅作参考。 |

## 选型、报价、制造与板厂

| 错误码 | 含义 | 处理建议 |
| --- | --- | --- |
| `CANVAS_SELECTION_INVALID` | 候选未知或不满足卡片硬约束。 | 选择合格候选或调整 `selectionConstraints`。 |
| `BOM_CONSTRAINT_VIOLATION` | 已绑定选型不再满足当前约束。 | 重新绑定合规器件或更新约束。 |
| `CANVAS_QUOTES_UNAVAILABLE` / `NO_OFFER` | 报价运行器失败，或模拟供应商无报价。 | 重试；`NO_OFFER` 是合法模拟场景，可换场景/供应商或器件。 |
| `MANUFACTURING_FILE_MISSING` | 制造包中的文件缺失。 | 重新生成制造包并复查就绪状态。 |
| `CANVAS_MANUFACTURING_SOURCE_MISSING` / `CANVAS_MANUFACTURING_MISSING` | 契约缺少 `boardPath` 或尚未生成制造包。 | 先设置并生成 `boardPath`，再生成制造包。 |
| `EDGE_CUTS_MISSING` / `EDGE_CUTS_OPEN` | PCB 板框缺失或未闭合。 | 在 PCB 上闭合 Edge.Cuts 板框后重新生成。 |
| `PANEL_FIT_FAILED` / `PANEL_TOO_FEW` / `EDGE_RAIL_TOO_SMALL` | 拼板设置无法容纳所需片数或工艺边。 | 调整 `manufacturingPanel` 尺寸或数量。 |
| `STACKUP_MISSING` / `IMPEDANCE_OUT_OF_TOLERANCE` | 缺少层叠数据或计算阻抗超出容差。 | 提供 `manufacturingImpedance.stackup`/规则，或调整走线几何/目标。 |
| `CANVAS_MANUFACTURING_NOT_READY` | 制造包未 READY 就请求交付清单/下单。 | 先修复就绪错误（文件、DFM）并复查。 |
| `CANVAS_BOARD_HOUSE_UNAVAILABLE` | 板厂适配器失败或未配置。 | 重试或使用内置模拟适配器；真实适配器需要配置。 |

## 固件构建

| 错误码 | 含义 | 处理建议 |
| --- | --- | --- |
| `PROJECT_NOT_FOUND` / `CONFIG_MISSING` / `ENVIRONMENT_NOT_FOUND` | PlatformIO 工程、`platformio.ini` 或 `[env:*]` 缺失。 | 生成固件工程或选择一个存在的环境。 |
| `INVALID_BUILD_INPUT` | 构建输入格式错误或引用不安全路径。 | 检查 `projectDir`、环境与参数。 |
| `FIRMWARE_BUILD_FAILED` | `pio run` 退出码非零。 | 查看构建结果中的错误行/输出尾部，修复代码或工具链后重新构建。 |
| `BUILD_TIMEOUT` | 构建超过超时时间。 | 首次下载工具链时可增大超时，或修复卡住的构建后重试。 |

## 留痕、知识、备份与脚本

| 错误码 | 含义 | 处理建议 |
| --- | --- | --- |
| `CANVAS_KNOWLEDGE_UNAVAILABLE` | Mimir 知识服务未挂载或调用失败。 | 确认 DSH profile 中已安装并运行 Mimir。 |
| `BACKUP_TARGET_NOT_EMPTY` | 备份目录已有文件。 | 换用新的空目录，或确认后传 `--force`。 |
| `BACKUP_INTEGRITY_FAILED` / `BACKUP_MANIFEST_INVALID` / `BACKUP_PATH_UNSAFE` | 备份缺文件、哈希不符，或 manifest/路径非法。 | 不要恢复失败的备份；在源机器重新创建备份。 |
| `RESTORE_TARGET_EXISTS` | 恢复会覆盖现有本地文件。 | 先查看 dry-run 计划，确认需要替换时再传 `--force`。 |
| `FIRMWARE_MANIFEST_MISSING` / `acceptance` 的 `FIRMWARE_PATH_SAFE` 问题 | 验收脚本发现清单缺失或不安全路径。 | 修正 `hermod.firmware.json` 后重跑验收。 |

## 扩展工具链、生成与验收错误码

### 工具链与执行器
| 错误码 | 含义 | 处理建议 |
| --- | --- | --- |
| `EXECUTOR_UNAVAILABLE` | 所需执行器服务未挂载或未启动。 | 确认插件与 Bundle 已加载且工具链已安装，然后重跑门禁。 |
| `KICAD_EXPORT_FAILED` / `SCHEMATIC_EXPORT_FAILED` / `PCB_EXPORT_FAILED` / `NETLIST_EXPORT_FAILED` / `SCHEMATIC_PARSE_FAILED` / `PCB_PARSE_FAILED` / `NETLIST_PARSE_FAILED` | KiCad 导出或解析步骤失败。 | 在 KiCad 中打开板/原理图，检查 `kicad-cli --version` 后重试。 |
| `ERC_FAILED` / `DRC_FAILED` / `DRC_SCHEMATIC_PARITY` | KiCad 检查器运行失败，或原理图与 PCB 不一致。 | 重跑 ERC/DRC，同步原理图与 PCB 后再检查。 |
| `SCHEMATIC_TOO_LARGE` / `SCHEMATIC_WRITE_FAILED` / `BOARD_TOO_LARGE` / `BOARD_WRITE_FAILED` | 生成产物超出大小上限或无法写入。 | 检查磁盘空间与输出路径，缩小设计或重新生成。 |
| `INVALID_INPUT` / `INVALID_DESIGN_SPEC` / `INVALID_DRAWING` / `INVALID_FIRMWARE_SPEC` / `INVALID_ENCLOSURE_INPUT` / `INVALID_POWER_DC` / `INVALID_TOLERANCE` / `INVALID_PROBE_INPUT` | 工具或脚本输入格式错误或超出允许范围。 | 按参数 Schema 与范围修正后重试。 |

### 设计生成与画布局部错误
| 错误码 | 含义 | 处理建议 |
| --- | --- | --- |
| `CANVAS_BOARD_GENERATION_FAILED` / `CANVAS_ENCLOSURE_GENERATION_FAILED` | 校验通过后设计产物生成失败。 | 查看结果中的 `errors`，修复报告的源或工具问题后重试。 |
| `CANVAS_FIRMWARE_UNAVAILABLE` / `CANVAS_SCHEMATIC_UNAVAILABLE` / `CANVAS_MESH_UNAVAILABLE` / `CANVAS_SELECTION_UNAVAILABLE` / `CANVAS_GATE_UNAVAILABLE` | 所需执行器服务缺失或产物无法读取用于预览。 | 确认已安装全部 Hermod 插件；先生成对应产物，再重新加载画布。 |
| `CANVAS_INTERNAL` / `CANVAS_UNKNOWN_ENDPOINT` / `CANVAS_SLOT_NOT_FOUND` / `CANVAS_DEBUG_NOT_FOUND` | 内部请求异常或模块槽位/调试会话不存在。 | 重新加载画布；若持续出现请更新 Bundle；缺失项请刷新快照。 |
| `DRAWING_SOURCE_MISSING` / `DRAWING_EXECUTOR_UNAVAILABLE` / `DRAWING_GENERATION_FAILED` / `DRAWING_EXPORT_FAILED` / `DRAWING_PREVIEW_UNAVAILABLE` | 图纸源缺失、执行器不可用/失败或预览不可用。 | 先生成原理图/PCB/STEP，确认 Thor/Magni 已挂载后重试。 |

### 机械、FEA 与选型
| 错误码 | 含义 | 处理建议 |
| --- | --- | --- |
| `ENCLOSURE_VENT_OVERLAP` / `ENCLOSURE_VENT_OUT_OF_BOUNDS` | 通风槽与开孔或彼此重叠，或无法放入侧壁。 | 更换侧壁、减少槽数/尺寸，或增大外壳。 |
| `ENCLOSURE_SOURCE_MISSING` / `ENCLOSURE_EXPORT_FAILED` / `ENCLOSURE_LID_EXPORT_FAILED` / `ENCLOSURE_OVERLAP` | 板 STEP 缺失、外壳或顶盖导出失败、或开孔重叠。 | 重新导出 STEP，调整连接器位置/开孔，检查顶盖写入磁盘空间后重试。 |
| `STEP_IMPORT_FAILED` / `MESH_FILE_NOT_FOUND` / `TESSELLATION_FAILED` / `GEOMETRY_CHECK_FAILED` | STEP 导入、网格化或几何检查失败。 | 重新导出 STEP，确认 CadQuery/OCP 与 STEP 路径后重试。 |
| `FEA_INVALID_INPUT` / `THERMAL_INVALID_INPUT` / `FEA_SOLVE_FAILED` / `DEFLECTION_LIMIT_EXCEEDED` / `STRESS_LIMIT_EXCEEDED` / `THERMAL_LIMIT_EXCEEDED` / `CLEARANCE_VIOLATION` | FEA/热分析输入、求解或限值失败，或间隙违规。 | 调整几何/材料/负载或间距；除非契约要求，这类检查为软约束。 |
| `SELECTION_MISSING` / `MISSING_REF` / `INPUT_NOT_FOUND` | 缺少必要的选型、参考位号或输入文件。 | 绑定卡片选型、修正位号并检查输入路径。 |
| `BOM_BELOW_MOQ` / `BOM_INSUFFICIENT_STOCK` / `BOM_LONG_LEAD_TIME` / `BOM_NO_OFFER` / `BOM_EXPORT_FAILED` / `BOM_PARSE_FAILED` | BOM/报价风险或 BOM 导出解析失败。 | 调整数量、场景或器件；重新导出 BOM 或修复来源。 |

### 制造、DFM 与存储
| 错误码 | 含义 | 处理建议 |
| --- | --- | --- |
| `MANUFACTURING_EMPTY` / `MANUFACTURING_FILE_EMPTY` / `MANUFACTURING_BOARD_MISSING` / `MANUFACTURING_GERBER_MISSING` / `MANUFACTURING_DRILL_MISSING` / `MANUFACTURING_POSITION_EMPTY` / `MANUFACTURING_EDGE_CUTS_MISSING` / `MANUFACTURING_BOM_INCOMPLETE` / `MANUFACTURING_DRC_FAILED` / `MANUFACTURING_DFM_UNAVAILABLE` | 制造包不完整或 DFM/DRC/BOM 就绪检查失败。 | 重新生成制造包，修复板框/DRC/BOM 问题后再检查就绪。 |
| `GERBER_EXPORT_FAILED` / `DRILL_EXPORT_FAILED` / `POSITION_EXPORT_FAILED` / `PCB_NOT_FOUND` | 制造导出失败或板文件缺失。 | 确认 `boardPath` 与 `kicad-cli` 后重新生成。 |
| `CANVAS_MANUFACTURING_FAILED` / `CANVAS_MANUFACTURING_UNAVAILABLE` | 制造包生成失败或 Thor 制造服务不可用。 | 确认 Thor 已挂载且板文件存在，查看结构化错误后重试。 |
| `PANEL_SPEC_INVALID` / `STACKUP_INVALID` / `IMPEDANCE_SPEC_INVALID` | DFM 拼板或阻抗规格格式错误。 | 修正契约中的拼板/叠层/阻抗字段后重查。 |
| `PANEL_LOW_UTILIZATION` | 拼板利用率低于建议阈值。 | 如需材料效率，可增大拼板或调整板数/尺寸。 |
| `BOARD_HOUSE_INVALID` | 板厂适配器返回非法响应。 | 重试或使用内置模拟适配器。 |
| `STORE_SOURCE_MISSING` / `STORE_SOURCE_INVALID` / `STORE_TARGET_NOT_EMPTY` / `STORE_MIGRATION_FAILED` / `STORE_DATABASE_MISSING` / `STORE_DATABASE_INVALID` / `STORE_BACKUP_FAILED` / `STORE_BACKUP_SAME_PATH` / `BACKUP_INVALID_ARGS` / `BACKUP_FAILED` / `RESTORE_FAILED` | 存储迁移、备份或恢复的输入/目标有问题。 | 检查源/目标路径，使用空目录或显式 `--force`，并只恢复已校验备份。 |

### 固件校验与验收
| 错误码 | 含义 | 处理建议 |
| --- | --- | --- |
| `FIRMWARE_ENTRY_MISSING` / `FIRMWARE_SOURCE_MISSING` / `FIRMWARE_MANIFEST_INVALID` / `FIRMWARE_UNSAFE_PATH` / `FIRMWARE_PATH_MISSING` / `FIRMWARE_OUTPUT_FAILED` | 固件工程文件/清单缺失、越界、格式错误或不可写。 | 修正 `hermod.firmware.json`、源文件或输出目录后重新生成。 |
| `FIRMWARE_SCHEMATIC_UNAVAILABLE` | 引脚校验需要原理图但 Thor 或导出不可用。 | 确认 Thor 已挂载且 `schematicPath` 存在，然后重跑检查。 |
| `BUILD_RESULT_INVALID` / `FIRMWARE_MANIFEST_SHAPE` / `FIRMWARE_SOURCES_PRESENT` / `FIRMWARE_ARTIFACTS_PRESENT` / `FIRMWARE_ARTIFACT_INVALID` / `FIRMWARE_ARTIFACT_MISSING` / `FIRMWARE_ARTIFACT_PRESENT` / `FIRMWARE_BUILD_PASSED` / `FIRMWARE_CHECK_PASSED` / `FIRMWARE_PINS_MATCH` / `FIRMWARE_MCU_MISMATCH` / `FIRMWARE_FRAME_PROTOCOL` / `FIRMWARE_FRAMES_VALID` / `FIRMWARE_OUTPUT_MISSING` | 验收脚本关于结果、产物、引脚或帧输出的检查项。 | 修复对应的固件工程或捕获输出，然后重跑 `acceptance.mjs`。 |

未列出的错误码请结合工具结果中的消息与 `details`/`errors`，或将诊断包附到[内测反馈](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml)。另见[本机安装](onboarding-local.zh.md)、[冷启动清单](cold-start-checklist.zh.md)与[状态与边界](status.zh.md)。
