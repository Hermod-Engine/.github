# Hermod 状态页

更新于 **2026-12-07**。状态以确定性测试与真实 DSH 验证为准，不以 LLM 自述为准。

## 当前里程碑

**M18-A — 采购闭环（已完成）**

- BOM 行聚合替代料，`bom.export` 输出确定性 CSV。
- `selection.alternate.promote` 重新校验硬约束后晋升替代料，原主选型回退为替代料。
- 画布 BOM 新增「替代」列与「导出 CSV」，选型面板新增「设为主选型」。

**M17 — 冷启动工程项与组织门户（已完成）**

- M17-A 升级决策执行闭环：✅
- M17-B 选型硬约束与锁定：✅
- M17-C 固件产物与清单检查：✅
- M17-D 冷启动工程项：doctor、候选池覆盖、种子 S/A、诊断包、示例工程、本地指标、画布备份、安装器：✅
- M17-E 组织门户：本页与 `.github/profile`、`docs/portal`：✅

## 确定性测试

| 仓库 | 命令 | 测试数 | 状态 |
|---|---|---|---|
| Heimdall | `pnpm test` | 113 | ✅ |
| Canvas | `pnpm test` | 33 | ✅ |
| Thor | `pnpm test` | 26 | ✅ |
| Magni | `pnpm test` | 15 | ✅ |
| Mimir | `pnpm test` | 16 | ✅ |
| Kvasir | `pnpm test` | 11 | ✅ |
| Bundle | `pnpm test` | 9 | ✅ |
| Bundle 发布门禁 | `pnpm validate` | 结构检查 | ✅ |

## 冷启动能力

| 能力 | 位置 | 状态 |
|---|---|---|
| 本机预检 | `dsh-hermod/scripts/doctor.mjs` | ✅ Node/DSH/KiCad/CadQuery/DSH_HOME/存储/磁盘 |
| 一键安装 | `dsh-hermod/scripts/install-beta.mjs` | ✅ 合并 profile + pnpm overrides + dry-run |
| 示例工程 | `dsh-hermod/examples/hello-hermod` + `sample.mjs` | ✅ KiCad/STEP/固件/契约 |
| 诊断包 | 画布「诊断包」+ `canvas.diagnostics` | ✅ 本地 JSON，含指标与 B 级留痕 |
| 本地指标 | `$DSH_HOME/hermod-metrics.jsonl` | ✅ JSONL，5 MB 轮转，不上传 |
| 画布备份 | `$DSH_HOME/hermod-canvases.json.bak` | ✅ 每次持久化前刷新 |
| 候选池覆盖 | `dsh-hermod-mimir/knowledge/candidates.json` | ✅ 20/20 内置选型类型 |
| 种子 S/A 知识 | `dsh-hermod-mimir/knowledge/seed.json` | ✅ 11 条（S 2 / A 9） |
| 采购 BOM 导出 | `canvas.bom.export` + 画布「导出 CSV」 | ✅ 含替代料与约束原因 |
| 替代料晋升 | `canvas.selection.alternate.promote` | ✅ 重新校验约束，原主选型回退 |

## 真实 DSH 验证

- M16-D / M17-A/B/C：画布切换、搜索、历史、嵌套卡布局、升级 apply/defer、选型约束、固件检查均已在实际 DSH 进程中验证。
- M17-D 安装态：使用七个 tarball 安装到全新 DSH_HOME/profile，`--dump-config` 正确展开 `dsh-hermod` 的六个插件层，Web 服务正常启动；`doctor` 识别 profile、31 个画布与 `.bak` 备份。
- M17-D 诊断包：真实 DSH 中 `canvas.diagnostics` 返回 `hermod-diagnostics@1`（23 个工程图节点、200 条 Kvasir 留痕、指标），读取前后 revision 均为 14；画布「诊断包」按钮下载 JSON 成功，提示「仅保存在本机」，无控制台错误。
- M17-D 指标/备份：Proposal 门禁后 `gate.run` 写入 `hermod-metrics.jsonl`；`hermod-canvases.json.bak` 在持久化后存在且保留上一版快照。
- M18-A：真实 DSH 中「主控单元」解锁 → 添加 RP2040 替代料 → 晋升（rev 29→32），主选型变为 RP2040、ESP32 自动回退为替代料；BOM 2 行，CSV 409 B 且含 `ESP32-S3-WROOM-1-N8R8 (Espressif) [主控单元]`；画布「导出 CSV」真实下载成功，无控制台错误。

## 已知限制

1. **候选池为本地种子数据**：价格与库存为示例缓存，未同步立创实时 API；绑定前请人工核对。
2. **固件只做清单检查**：不执行构建、不验证编译产物；`firmwareCheck` 只证明 manifest/entry/sources 结构合法。
3. **升级 apply 不自动换料**：写入 `upgrades/acceptance` 与后续决策，但不会自动改写已锁定选型。
4. **FEA/热为软约束**：结果带置信度（线性静力 medium、热 low），不能单独作为硬门禁。
5. **仅本机 profile**：无多用户、云同步或共享画布；每人数据独立。
6. **未发布 npm registry**：内测通过本地 tarball + `pnpm.overrides` 安装；正式 registry 解析仍待发布流程确认。
7. **平台验证**：macOS + Node 22 + KiCad 10.0.8 + CadQuery 2.8 已验证；Linux/Windows 尚未完整回归。
8. **画布交互**：拖拽使用 HTML5 dataTransfer，暂不支持触屏手势与 pointer 坐标拖拽。

## 下一阶段（建议）

1. M18-B：立创/Mouser 实时报价与库存同步（需凭证与缓存失效策略）。
2. M18-C：固件真实构建门禁（ESP-IDF/Zephyr 适配），仍返回结构化证据。
3. M18-D：升级 apply 自动生成替代料/换料决策，并重新校验 BOM 约束。
4. M18-E：Linux/Windows 安装与 CI 矩阵；注册表发布与签名。
