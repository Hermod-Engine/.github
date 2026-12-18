# 术语表

[English](glossary.md) · [中文](glossary.zh.md) · [Français](glossary.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Hermod 文档、画布 UI、工具输出与错误消息中使用的常见术语。每条术语链接到详细说明所在指南或参考页。

| 术语 | 含义 |
| --- | --- |
| **画布（Canvas）** | 一条设计工作区记录（`CanvasSnapshot`），保存需求契约、决策、热点、历史、门禁报告与可选设计树，持久化在 `$DSH_HOME`。 |
| **契约（Contract）** | 附着在画布上的结构化 JSON：`requirement`、产物路径（`schematicPath`、`boardPath`、`stepPath`、`firmwarePath`）、`enclosure`、`design`、`manufacturing*`、选型与复核记录。门禁校验其中的字段。 |
| **Revision / CAS** | 每次写入递增 `revision`。写入可带 `expectedRevision`；不匹配返回 `CANVAS_REVISION_CONFLICT` 并重载权威快照。修改 `Accepted`/`Rejected` 画布会退回 `Draft`。 |
| **阶段 / 检查点** | 六个有序门禁：`proposal`、`sourcing`、`electrical`、`mechanical`、`cross_domain`、`debug`。通过推进画布；失败保持 `Draft` 并记录证据。 |
| **门禁报告（Gate report）** | 存在 `gateReports` 中的结构化结果：工具、passed、library_version、errors、evidence 与 details。 |
| **证据信封（Evidence envelope）** | 执行器统一返回结构 `{ passed, evidence, library_version, errors, details }`；模型说“做完了”不算数。 |
| **设计规格（Design specification）** | 把需求确定性编译为功能块、电源轨、接口、包络、固件配置（引脚、I²C 设备、USB 描述符）与缺口（`buildDesignSpec`，版本 `hermod-design-spec@0.1.0`）。 |
| **脚手架词表** | 生成器支持的一组聚焦电路与结构（电源输入、3.3 V 稳压、一个 MCU、I²C 传感器/显示、USB Type-C、外壳、固件目标）。不支持的能力成为显式必填缺口。 |
| **设计树 / 卡片** | 建议的功能层次（产品 → 域 → 功能卡 → 产物）。卡片有端口、状态（`Draft`/`Accepted`/`Rejected`/`Withdrawn`）、可选 `selectionType`、主选型 `selection` 与 `alternates`。 |
| **决策节点（CCS）** | 信息缺失或冲突时生成的卡片：证据摘要、2–4 个带成本/风险/下游影响的选项、可选推荐与自由文本逃生舱。 |
| **推荐（Recommendation）** | Mimir 基于 S/A 级知识附加到决策节点的建议：选项、档位、置信度、依据与下游影响；P 级永不参与推荐。 |
| **风险热点** | 挂在决策或契约字段上的严重级标记（`Critical`/`Warning`/`Info`），按严重级排序并可跳转证据。 |
| **产物（Artifact）** | 契约中跟踪的生成文件或包：原理图、PCB、STEP、外壳、固件、图纸、制造包。 |
| **工作区投影** | 从快照生成的只读图（`canvas.workspace`）：产品/域/卡/产物，带徽标、就绪度与确定性 `nextActions`。读取不递增 revision。 |
| **下一动作** | 工作区投影派生的确定性优先动作（回答决策、补契约、运行门禁、生成产物、复核 BOM、打开调试）。 |
| **选型 / 硬约束** | 带属性/端口快照的已绑定器件。卡片约束（`min`/`max`/`equals`/`includes`）拒绝不合格候选；锁定主选型需先解锁才能替换。 |
| **替代料 / 晋升** | 卡片上的备选器件（最多 8 个）。晋升时重新从 Mimir 取候选、复检约束并替换主选型，原主选型回到替代料。 |
| **选型复核** | 选型相关升级应用后生成的决策：`keep`、`switch:<mpn>`（未锁定时）或 `defer`；写入卡片 `selectionReviews[]`，支持撤销、批量、对比与回放。 |
| **BOM** | 汇总物料清单，含替代料、报价风险、锁定状态与约束问题，可导出确定性 CSV。 |
| **供应商报价** | 五种场景的确定性模拟报价（价格、库存、MOQ、交期）；真实分销商适配器需凭证与授权。 |
| **制造包** | `kicad-cli` 生成的 Gerber、Excellon 钻孔与坐标 CSV，含就绪检查与 DFM 预检（板框、拼板、IPC-2141 阻抗）。 |
| **交付清单** | 制造包文件的本地-only SHA-256 列表（`transport: "local"`）；Hermod 不上传文件。 |
| **板厂（Board house）** | 可插拔报价/下单适配器；内置为确定性模拟（`SIM-…` 回执），不发起网络请求。 |
| **软约束** | 咨询性检查（线性梁 FEA 中等置信度、一维热阻低置信度），除非契约要求否则不阻断。 |
| **知识分档（S/A/P/B）** | 策展 S/A 条目可参与推荐；Kvasir 产出的 B 级留痕需经确定性阈值（B → P）与人工审核（P → A/Rejected）晋升，P 级永不参与推荐。 |
| **留痕 / 回流** | Kvasir 将决策、热点、revision、调试确认与执行器失败压缩为“症状→根因→对策”的 B 级 JSONL 留痕，存于 `$DSH_HOME`。 |
| **调试会话 / 升级** | 记录的症状及其确定性候选卡、实测证据门禁与升级提案；提案可转为 `upgrade.<cardId>` 决策，写入 upgrades/acceptance 或暂缓。 |
| **SSE / 监听** | 通过 `GET /hermod/events` 推送 `revision` 事件（15 秒心跳），不可用时回退 `canvas.watch` 长轮询。 |
| **Doctor** | Bundle 预检脚本（`scripts/doctor.mjs`），检查 Node、DSH、KiCad、CadQuery、PlatformIO、存储、磁盘与版本偏差并给出修复提示。 |
| **本地-only** | 画布、留痕、指标、生成设计与诊断均保存在 `$DSH_HOME`；诊断包在浏览器本地组装，不自动上传。 |

另见[指南](guides/quickstart-10-minutes.zh.md)、[模型工具参考](reference/tools.zh.md)、[画布 RPC 参考](reference/rpc.zh.md)、[错误码与处理](errors.zh.md)与[贡献指南](contributing.zh.md)。
