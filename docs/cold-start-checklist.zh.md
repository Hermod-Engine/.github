# Hermod 冷启动检查清单

[English](cold-start-checklist.md) · [中文](cold-start-checklist.zh.md) · [Français](cold-start-checklist.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> 预发布：Hermod 0.1.0 已发布到 npm（`dsh-hermod@0.1.0` 及七个插件包）；内测仍可通过本地 tarball 安装。

用于内测第一周：逐项勾选，确认「安装 → 画布 → 门禁 → 图纸 → 调试 → 诊断」完整可复现。任何一步失败都请附带诊断包反馈。

## A. 环境与安装

- [ ] Node.js ≥ 24.9（推荐 24 LTS）
- [ ] `pnpm --version` 为 9.x
- [ ] `dsh --version` 为 `0.2.2-rc.5`
- [ ] KiCad 10.0.8 可用：`kicad-cli --version`，或已安装到平台默认目录（macOS app bundle / Linux `/usr/bin` / Windows `%ProgramFiles%\KiCad`），必要时设置 `KICAD_CLI_PATH`
- [ ] `$HERMOD_PYTHON -I -c "import cadquery; print(cadquery.__version__)"` 为 2.8
- [ ] Windows 使用 `python` 与 `.venv\Scripts\python.exe`；macOS/Linux 使用 `python3` 与 `.venv/bin/python`（`HERMOD_PYTHON` 覆盖默认值）
- [ ] 八个 tarball 齐全（Bundle + 七插件，含 `dsh-hermod-brokkr`）
- [ ] `install-beta.mjs --dry-run --json` 显示 7 个 `file:` 依赖与 `dsh-hermod` bundle
- [ ] 正式安装后 `node_modules/dsh-hermod/package.json` 存在
- [ ] `doctor.mjs` 无 `FAIL`，已知 `WARN` 均有修复记录

## B. 画布与提案

- [ ] `dsh --profile hermod` 启动，左侧栏出现 Hermod
- [ ] 新建画布成功，产品节点可见
- [ ] 填写名称/用途/约束，契约写回后 revision 增加
- [ ] 生成工程建议树（约 17 张功能卡）
- [ ] 刷新页面后画布、树、契约恢复
- [ ] 画布下拉显示确定性标题（需求名或根卡标题）

## C. 选型与 CCS

- [ ] 门禁缺字段时生成决策节点，而非硬错误
- [ ] 决策卡显示 Mimir 推荐（S/A）或「暂无依据」
- [ ] 手工补充后决策解答写回契约，画布回到 `Draft`
- [ ] 选型候选覆盖：`compute.mcu`、`sense.temperature.i2c`、`interface.usb`、`mechanical.enclosure`、`firmware.application`
- [ ] 绑定主选型后 BOM 汇总数量正确
- [ ] 设置硬约束后不满足的候选被禁用
- [ ] 锁定主选型后无法替换，解锁后可替换
- [ ] 添加替代料后 BOM 明细「替代」列可见
- [ ] 替代料晋升为主选型成功，原主选型回退为替代料且重新校验硬约束
- [ ] 「导出 CSV」下载的 BOM 包含替代料与约束问题列
- [ ] 「刷新报价」切换「缺货」场景后 BOM 显示库存不足/交期过长，切回「正常」后风险清空（模拟数据）

## D. 电子与机械证据

- [ ] 电子门禁运行 ERC，证据卡显示 PASS/FAIL、`library_version`、错误码
- [ ] 电子门禁运行 DRC，短路夹具返回 `DRC_ERROR` 且定位到焊盘
- [ ] 机械门禁运行 STEP 几何检查
- [ ] 几何视图渲染真实三角网格（WebGL 或软件光栅）
- [ ] 证据卡「定位原理图/定位几何」可聚焦违规位置
- [ ] 跨域 FEA/热可选检查失败只生成 `Warning` 热点
- [ ] 绑定 5 V 电源到 3.3 V 主控后运行 `cross_domain` 门禁，返回 `INTERFACE_VOLTAGE_MISMATCH` 决策节点与 Critical 热点
- [ ] 协议不匹配（如 UART 源接 I2C 目标）返回 `INTERFACE_PROTOCOL_MISMATCH`
- [ ] 契约峰值电流超过已绑定电源容量时返回 `POWER_BUDGET_EXCEEDED`

## E. 图纸与固件

- [ ] 生成原理图 SVG 并内联预览
- [ ] 生成 PCB 图纸 SVG
- [ ] 生成 BOM / 网表并返回行数
- [ ] 导出 STEP，`stepPath` 写回契约
- [ ] 生成机械图纸 SVG
- [ ] 固件清单检查 PASS；缺少 manifest 时返回 `FIRMWARE_MANIFEST_MISSING`
- [ ] 声明 `mcuRef` 与 `pins[]` 后，引脚与原理图网络一致时 PASS，`pinCheck` 显示匹配数
- [ ] 期望网络错误时返回 `FIRMWARE_PIN_NET_MISMATCH`，缺失引脚返回 `FIRMWARE_PIN_MISSING`
- [ ] 声明 `pins[]` 但契约缺少 `schematicPath` 时返回 `FIRMWARE_SCHEMATIC_MISSING`
- [ ] 失败图纸生成不推进 revision、不伪造路径
- [ ] 设置 `boardPath` 后「生成制造包」产出 Gerber/钻孔/坐标文件并显示 READY
- [ ] 删除包内任一文件后「重新检查」返回 `MANUFACTURING_FILE_MISSING` 并显示 BLOCKED
- [ ] 契约缺少 `boardPath` 时返回 `CANVAS_MANUFACTURING_SOURCE_MISSING` 且 revision 不变
- [ ] 配置 `manufacturingPanel` 后 DFM 显示拼板片数与利用率；工艺边过小返回 `EDGE_RAIL_TOO_SMALL`
- [ ] 配置 `manufacturingImpedance` 后 DFM 显示计算阻抗；目标偏离时 `IMPEDANCE_OUT_OF_TOLERANCE` 阻断就绪
- [ ] 就绪后「生成交付清单」返回 SHA-256 文件清单，`transport=local` 且不上传
- [ ] 未就绪时 `manufacturing.handoff` 返回 `CANVAS_MANUFACTURING_NOT_READY`

## F. 调试与知识回流

- [ ] 提交症状后定位候选功能卡
- [ ] 每条建议带证据才能通过
- [ ] 全部通过后会话 `confirmed`，Kvasir 写入 `debug-confirmed`
- [ ] 升级提案可生成 `upgrade.<cardId>` 决策节点
- [ ] apply 写入卡片 `upgrades/acceptance`；defer 写入 `deferredUpgrades` + Warning 热点
- [ ] Mimir 检索 B 级留痕标记 `promotionRequired`
- [ ] P 级晋升记录不出现在推荐中

## G. 冷启动工具

- [ ] `sample.mjs` 生成 `~/hermod-sample/contract.json`，路径均为绝对路径
- [ ] 示例契约可完成一次 Proposal → Mechanical 门禁
- [ ] 画布「诊断包」下载成功，JSON 包含 canvas/workspace/metrics/kvasirTraces
- [ ] `$DSH_HOME/hermod-canvases.json.bak` 在第二次写入后存在
- [ ] `$DSH_HOME/hermod-metrics.jsonl` 含 `gate.run` 或 `canvas.event`
- [ ] 删除/损坏主画布文件后，DSH 拒绝静默覆盖（先备份再测试）

## H. 反馈

- [ ] 提交 [内测反馈](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml)
- [ ] 附 `doctor --json` 与诊断包（已检查敏感路径）
- [ ] 注明失败阶段、检查名、错误码、复现步骤
