# 故障排查

[English](troubleshooting.md) · [中文](troubleshooting.zh.md) · [Français](troubleshooting.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Hermod 以结构化错误码报告问题，而不是静默放行或失败。请先运行 `doctor`，阅读错误码与证据详情，再对照下方章节。完整错误码见[错误码与处理](errors.zh.md)，任务演练见[指南](guides/quickstart-10-minutes.zh.md)。

## 首先检查

```bash
node node_modules/dsh-hermod/scripts/doctor.mjs
kicad-cli --version
python3 -c "import cadquery; print(cadquery.__version__)"
pio --version
```

- Node.js 必须 ≥ 24.9.0（`dsh@0.2.2-rc.5` 的要求）。
- `doctor` 输出 READY/WARN/FAIL；缺少可选工具（KiCad、CadQuery、PlatformIO）是带修复命令的 WARN，不会伪造通过。
- 求助前先从画布顶部导出诊断包；除非你主动附到反馈中，它只保存在本地。

## 工具链问题

### `KICAD_MISSING` 或导出错误（`KICAD_EXPORT_FAILED`、`SCHEMATIC_EXPORT_FAILED`、`PCB_EXPORT_FAILED`、`NETLIST_EXPORT_FAILED`）

- 安装 KiCad 10.0.8，或用 `KICAD_CLI_PATH` 指向 `kicad-cli`。
- 默认路径：macOS `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`；Linux `/usr/bin/kicad-cli`；Windows `%ProgramFiles%\KiCad\<version>\bin\kicad-cli.exe`。
- 若解析或导出失败，在 KiCad 中打开板/原理图检查；修复后重新运行设计生成或门禁。

### `CADQUERY_MISSING` 或几何失败（`STEP_IMPORT_FAILED`、`TESSELLATION_FAILED`、`GEOMETRY_CHECK_FAILED`）

- 在 Python venv 中安装 `cadquery==2.8.0` 并把 `HERMOD_PYTHON` 指向该解释器；Magni 测试可用 `MAGNI_TEST_PYTHON`，插件默认使用 `HERMOD_PYTHON` 或平台默认值。
- 重新导出板 STEP，确认 `stepPath` 存在。缺少 CadQuery 会报错，绝不当成几何检查通过。

### `PIO_MISSING`、`ENVIRONMENT_NOT_FOUND`、`FIRMWARE_BUILD_FAILED`、`BUILD_TIMEOUT`

- 安装 PlatformIO Core 6.x（`pio`），不在 `PATH` 时设置 `PLATFORMIO_PATH`。没有它仍可生成工程，但构建需要。
- `ENVIRONMENT_NOT_FOUND`：选择 `platformio.ini` 中声明的环境（生成器默认使用目标名）。
- PlatformIO 首次下载工具链可能耗时数分钟；应增大超时而不是盲目重试。

## 设计生成问题

- `CANVAS_DESIGN_INCOMPLETE`：解决设计规格列出的必填缺口（相机/电机/无线等不支持能力会作为缺口呈现）。
- `CANVAS_DESIGN_UNAVAILABLE` / `CANVAS_*_UNAVAILABLE`：插件服务未挂载（Thor/Magni/Brokkr/Mimir）。确认 DSH profile 已加载 Bundle 与插件。
- `BOARD_ENVELOPE_TOO_SMALL` / `CANVAS_BOARD_ENVELOPE_TOO_SMALL`：错误会给出所需宽深；增大机械包络或减少元件。
- `ENCLOSURE_ENVELOPE_TOO_SMALL`：增大包络或重新生成板/外壳；错误包含所需尺寸。
- `ENCLOSURE_VENT_OVERLAP` / `ENCLOSURE_VENT_OUT_OF_BOUNDS`：通风槽与开孔冲突或超出侧壁；更换侧壁、调整槽数/尺寸或外壳尺寸。
- `DRAWING_SOURCE_MISSING`：先生成前置产物（原理图 → PCB → STEP → 机械图纸）。
- 生成失败不会推进 revision；若另一会话可能已修改，请刷新画布（`CANVAS_REVISION_CONFLICT` 会重载最新状态）。

## 门禁、证据与决策

- 门禁失败会保持 `Draft` 并生成风险热点或决策卡。打开证据卡查看错误码/路径，修复产物后重新运行门禁。
- `OUT_OF_ENCLOSURE` / `COMPONENT_OVERLAP`：板件或零件未容纳在外壳内；围绕当前板重新生成外壳或调整零件/包络。
- `ERC_ERROR` / `DRC_ERROR` / `DRC_UNCONNECTED`：打开证据卡定位高亮引脚/焊盘，修复原理图/板后重跑。
- 软约束（`FEA_INVALID_INPUT`、挠度/应力/热限值、`CLEARANCE_VIOLATION`）带置信度，除非契约要求否则仅作参考。
- 跨域冲突生成 CCS 决策节点（`interfaces.<edgeId>`）；点选选项或填写自由文本后重跑门禁。

## 固件与验收

- `FIRMWARE_MANIFEST_MISSING` / `FIRMWARE_MANIFEST_INVALID` / `FIRMWARE_SOURCE_MISSING`：修正 `hermod.firmware.json` 或重新生成固件工程。
- `FIRMWARE_PIN_NET_MISMATCH` / `FIRMWARE_PIN_MISSING` / `FIRMWARE_MCU_MISSING`：从原理图重新生成固件，或修正 `mcuRef`/`pins[]`。
- `FIRMWARE_FRAME_PROTOCOL` / `FIRMWARE_FRAMES_VALID`：工程缺少 `HERMOD_FRAME_PROTOCOL` / `HERMOD_FRAME v1` 输出，或捕获帧与清单不符。修改清单后重新构建，并用 `--output` 传入捕获的标准输出。
- `FIRMWARE_OUTPUT_MISSING`：检查标准输出捕获文件路径，传入存在的文件。
- 默认不暴露烧录与在板调试；它们需要真实设备与显式授权。

## 画布同步、存储与恢复

- `CANVAS_REVISION_CONFLICT`：另一会话先写入。客户端会重载权威快照；请检查后重试，不要盲目重放旧写入。
- 实时更新使用 SSE `/hermod/events`，不可用时回退长轮询 `canvas.watch`。若更新停止，检查 DSH 进程是否可达；客户端 2 秒后重试。
- `CANVAS_STORE_INVALID` / `STORE_DATABASE_INVALID`：不要覆盖存储文件；用 `.bak` 或已校验备份通过 `restore-profile.mjs` 恢复。
- 升级前先备份：

```bash
node node_modules/dsh-hermod/scripts/backup-profile.mjs --out <空目录>
```

  恢复前先预演（会先校验哈希）：

```bash
node node_modules/dsh-hermod/scripts/restore-profile.mjs --backup <dir> --dry-run
node node_modules/dsh-hermod/scripts/restore-profile.mjs --backup <dir> --force
```

## 模拟与本地-only 行为

- 元件候选为本地种子数据；供应商报价、板厂报价与下单均为确定性模拟。Hermod 不上传数据、不产生真实订单。
- 真实分销商/板厂适配器需要凭证与显式授权；不要把模拟结果当作采购数据。
- 共享使用单一已认证 DSH 身份：持有 DSH token 的浏览器共享画布；分用户权限等待多 principal 支持。

## 仍未解决？

请带上 `doctor --json`、诊断包、阶段/检查名、错误码与复现步骤提交[内测反馈](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml)。另见[错误码](errors.zh.md)、[冷启动清单](cold-start-checklist.zh.md)与[状态与边界](status.zh.md)。
