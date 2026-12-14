# Hermod 状态页

[English](status.md) · [中文](status.zh.md) · [Français](status.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> 预发布：Hermod 0.1.0 已发布到 npm（`dsh-hermod@0.1.0` 及七个插件包）；内测仍可通过本地 tarball 安装。

更新于 **2026-12-14**。状态以确定性测试与真实 DSH 验证为准，不以 LLM 自述为准。

文档提供 **English / 中文 / Français** 三语版本；门户、组织规范与各仓库 README 采用相同的拆分。门户由 `mkdocs.yml`（三语后缀页面 + `hooks/i18n_links.py`）经 MkDocs Material 构建，并由 `.github/workflows/pages.yml` 发布；构建后会把 `sitemap.xml` 复制到每个页面目录，使 Material 的语言切换预取能解析本地化 sitemap 而不再记录 404。各 README 内嵌 10 组详细架构图，每种语言一套 SVG。架构图由 `.github/scripts/diagrams/generate.py` 生成，`.github/scripts/check-docs.py` 校验三语拆分与相对链接。

## 当前里程碑

**M33 — 固件模板、生成引脚头文件与原理图引脚契约（已完成）**

- Brokkr `brokkr_generate_firmware` 现写出 `include/hermod_board.h`（`HERMOD_TARGET`、`HERMOD_PIN_COUNT`、`HERMOD_HAS_I2C` 与 `HERMOD_PINS` 表）及按目标生成的模板入口：native 打印引脚表与 3 个 tick，ESP-IDF `app_main` 使用 FreeRTOS 延时，Arduino 通过 Serial 输出并在引脚声明任意 `i2c.*` 功能时初始化 `Wire`。`details` 新增 `template`、`header`、`mcuRef` 与 `features{i2c}`；工程共 5 个文件。
- Heimdall 设计规格携带脚手架固件引脚契约（`mcuRef: "U2"`；引脚 1 逻辑轨 `+3V3`/`VIN` `power.vdd`、引脚 2 `GND`、存在 I2C/传感器/显示时引脚 3/4 `SDA`/`SCL`）。`generateFirmware` 仅在契约有 `schematicPath` 时向 Brokkr 传递 `mcuRef`/`pins`，使引脚校验针对真实原理图网表运行；`contract.design.firmware` 记录 `mcuRef`、`template` 与 `header`。Thor `thor_export_schematic` 将 KiCad 根页 `/` 前缀归一化（`/GND` → `GND`），使原理图标签与固件引脚契约一致。
- 画布设计规格显示「固件 native · c · 4 引脚 · U2」；固件结果显示「模板 / 头文件 native-main · include/hermod_board.h」与「引脚校验 U2: 4/4 匹配」。测试：Thor 42、Brokkr 18、Heimdall 245、Canvas 44，八仓库合计 422。
- 安装态验证：native + I2C 需求生成原理图与固件工程（5 个文件、2,086 B）；`firmware.check` 匹配 4/4 个 U2 引脚，真实 `firmware.build` 在 497 ms 内产出 `.pio/build/native/program` 33,496 B，运行后打印目标/引脚映射/tick 0–2；Playwright UI 展示规格固件字段、模板头文件与引脚校验，无控制台错误。

**M32 — 连接感知 PCB 布局、去耦电容与布线指标（已完成）**

- Thor 原理图/板电路模型新增去耦电容：`C1`（100 nF，逻辑轨）与存在稳压器时的 `C2`（1 uF，输入轨），均使用内嵌 `hermod:C` 符号并接地；真实 ERC 保持通过。
- `thor_generate_board` 的包络网格布局改为连接感知：依据网表计算器件对权重并对高扇出网络降权（`1 / (fanout - 1)`），连接器锚定首格，之后每个器件贪心放入加权曼哈顿距离最小的空格，`C1` 固定紧邻 MCU、`C2` 紧邻稳压器；B.Cu 总线通道按焊盘数量降序排列。`details` 新增 `partPlacements`、`laneOrder`、`routingMetrics{hpwlMm,riserLengthMm,busLengthMm,totalTrackLengthMm}` 与 `layout` 证据行；无包络单行布局结构保持不变。
- Heimdall 把 `routingMetrics` 与 `laneOrder` 写入 `contract.design.board`（缺失为 `null`），画布设计面板显示「布局布线 HPWL 220.16 mm · 走线 597.06 mm · 通道 +3V3 → GND → VIN → SCL → SDA」。测试：Thor 42（真实 KiCad ERC/DRC 与布局断言）、Heimdall 243、Canvas 44；八仓库合计 419（数量不变）。
- 安装态验证：120 × 80 × 30 mm 需求生成 4 × 2 网格、板框 67.84 × 58.16 mm，8 元件 / 5 网络 / 27 条走线 / 22 个过孔，J1 位于前边 -24.65，C1 紧邻 U2、C2 紧邻 U1，HPWL 220.16 mm、总走线长度 597.06 mm（单行布局 1333.28 mm）；真实 DRC 0 error / 0 未连接 / 8 条封装库 warning；STEP 42,367 B、带 J1 前侧开孔的 60,755 B 外壳，机械门禁通过（`Proposed`、revision 8）；Playwright UI 展示布局指标且无控制台错误。

**M31 — 生成外壳的连接器开孔与避让（已完成）**

- Thor `thor_generate_board` 新增连接器定位元数据（`details.connectors`：`id`、`reference`、`kind`、`edge`、`positionMm`、`widthMm`、`depthMm`、`heightMm`、`centerMm`）、最终板框（`details.bounds`）与 `connectors` 证据行。连接器本体为标称脚手架包络（J1 电源输入：10 × 10 mm 占位、板上方 6 mm）；板边映射为 `left=-X`、`right=+X`、`front=-Y`、`back=+Y`，坐标与板/STEP 一致。
- Magni `magni_generate_enclosure` 接受可选 `connectors[]` 与 `openingMarginMm`（默认 1.0）：从板顶向上切出矩形侧壁开孔，直到连接器高度 + 余量（高于壁顶时贯穿开放顶），返回 `openingCount`/`openings[]`（含开口盒子与证据）。重叠开孔返回 `ENCLOSURE_OPENING_OVERLAP`，连接器超出板框返回 `ENCLOSURE_CONNECTOR_OUTSIDE_BOARD`，开孔超出壁面返回 `ENCLOSURE_OPENING_OUT_OF_BOUNDS`，均不写文件；不传连接器时外壳与旧行为一致。
- Heimdall 把板连接器归一化写入 `contract.design.board.connectors`，在 `generateEnclosure` 中透传给 Magni，并把 `contract.enclosure.openings` / `openingCount` 与 `contract.design.enclosure.openings` 写回契约；失败映射为 `CANVAS_ENCLOSURE_GENERATION_FAILED` 且不改 revision。画布设计面板显示「连接器开孔 J1 · front 12×4 mm」。测试：Thor 42、Magni 19、Heimdall 243、Canvas 44，八仓库合计 419。
- 真实 DSH 验证：全新 120 × 80 × 30 mm 需求（含 `mounting`）生成板并保存 `J1`（`power-input`、`front`、-16.65），生成 60,760 B 外壳，开孔 `J1 front 12 × 4 mm` 位于 x [-22.65, -10.65]、z [1.52, 5.52]，机械门禁通过（真实 BRep 容纳检查、`Proposed`、revision 8）；实时 UI 点击「生成外壳」后显示「连接器开孔 J1 · front 12×4 mm」，无控制台错误。

**M30 — SSE 实时变更推送（已完成）**

- Heimdall 新增持久订阅（`CanvasService.subscribe`）与需认证的 `GET /hermod/events?canvasId=<id>&since=<revision>` SSE 端点（复用现有 `/hermod` 路由）：`revision` 事件载荷与 `canvas.watch` 一致，空闲流每 15 秒发送 `: ping` 注释，客户端断开或插件卸载会关闭流并释放订阅；`canvas.watch` 保留为兼容端点。
- 画布客户端通过 `fetch` 流读取 SSE，经 `canvas.get` 采纳推送的 revision；当流端点返回 404/405/415/501（旧版 Heimdall）时回退到 `canvas.watch` 长轮询。测试：Heimdall 243（订阅 + SSE 路由/认证/心跳/兼容 watch）、Canvas 44（SSE 同步 + 长轮询回退），八仓库合计 418。
- 真实 DSH 验证：页面只建立 1 条 `GET /hermod/events`（`text/event-stream`），`canvas.watch` 调用 0 次；另一会话经认证桥把 r19 修订到 r20，页面在 29 ms 内刷新并显示「检测到其他会话更新，已同步到 r20。」，无控制台错误。

**M29 — npm Trusted Publishing 自动化（已完成）**

- 八个包仓库均新增 `.github/workflows/release.yml`：`v*` tag 触发（另有 `workflow_dispatch` 试运行，`publish=false` 默认不发布），在 `ubuntu-latest` 使用 `permissions: id-token: write`，固定 npm 11.7.0，校验 tag 与 `package.json` 一致，运行 typecheck/test/build（Bundle 为 test/validate），最后执行 `npm publish --access public`；不设置 `registry-url` 或 npm token。provenance 由 npm 的 OIDC 交换自动生成。
- 组织模板 `dsh-plugin-release.yml` / `dsh-bundle-release.yml` 与工作流保持一致；`scripts/check-release-workflows.mjs` 校验全部八个仓库（`OK: 8 release workflows use tag-triggered npm Trusted Publishing`）；三语发布手册 `docs/releasing.md`、`.zh.md`、`.fr.md` 记录一次性 npm Trusted Publisher 注册（Hermod-Engine、仓库、工作流 `release.yml`、2FA）与按依赖顺序推送 tag 的流程。
- 2026-12-14 已验证：八个 Trusted Publisher 均已注册。`dsh-hermod-thor` 的 `workflow_dispatch` 试运行（`publish=false`）通过；八个仓库的 `publish=true` 均完成 typecheck/test/build 并通过 OIDC 交换获得授权，仅在预期的 `You cannot publish over the previously published versions: 0.1.0` 版本冲突处停止。之后推送 `v<version>` tag 即可发布，无需任何 npm token 或 bypass-2FA token。

**M28 — npm 安装态回归（已完成）**

- 从内置 `web` 模板创建全新 profile，用 `dsh plugin add -w` 安装已发布的 `dsh-hermod@0.1.0`（无 `file:` 覆盖）；八个包全部从公共 registry 解析，并自动把 `dsh-hermod` 加入 bundle 列表。
- 设置 `HERMOD_PYTHON` 指向 CadQuery venv、`PLATFORMIO_PATH` 指向 PlatformIO 后，安装包的 `doctor` 返回 `ready:true`（9 pass / 0 warn），`validate-bundle` 无错误。
- 通过真实的认证 `/hermod/*` HTTP 桥：生成原理图、PCB、STEP、外壳与 native 固件（5 个产物），六阶段门禁全部通过（真实 ERC/DRC、BRep 几何、Brokkr 构建），达到 revision 19 `Proposed`、6 份门禁报告、0 决策、0 热点。浏览器加载画布无控制台错误；重启后画布恢复为 revision 19 与 17 张设计树卡片。

**M27 — npm 0.1.0 首发（已完成）**

- 八个包已发布到公共 npm registry 的 `latest` 标签：`dsh-hermod-thor`、`dsh-hermod-magni`、`dsh-hermod-mimir`、`dsh-hermod-kvasir`、`dsh-hermod-brokkr`、`dsh-hermod-canvas`、`dsh-hermod-heimdall` 与 `dsh-hermod`。
- registry 元数据确认八个包均为 `latest=0.1.0`，且每个已发布 shasum 与本地发布日志一致。在空目录执行 `npm install dsh-hermod@0.1.0` 成功安装 28 个包，其中包括全部八个 0.1.0 的 Hermod 包。
- 发布使用带 bypass 2FA 的 granular token；npm 先创建短时 `0.0.0-stage` 占位版本，处理完成后把 `0.1.0` 提升为 `latest`。

**M26 — 精密仪器式工作区 UI（已完成）**

- 画布采用 GitHub 组织徽标作为品牌锚点：应用页头、侧栏面板入口与空状态使用同一枚 logo，并以 data URI 内嵌进客户端包（运行时不发网络请求）。
- 新增 token 层从 `Canvas` / `CanvasText` 派生表面、文字与分隔线，DSH 明暗主题都保持可读，并把唯一一种信号橙留给焦点、激活镜头与阻断。顶部现在是「品牌 + 画布选择/工具 + 编号六阶段镜头 + 遥测摘要」；导航、Inspector 标签、标题栏式图节点、图纸 Dock、搜索与度量抽屉共用同一套字号与 2 px 几何。
- 图首次打开为桌面 70%（手机 50%），「适配」仍可显示全图；缩略图、平移与缩放行为不变。1440 / 900 / 390 px、深色模式与安装态真实流程（原理图 r2→r3、图纸预览 r3→r4）均无控制台错误。
- 截图：[工作区](portal/assets/ui/workspace.png) · [选型](portal/assets/ui/selection.png) · [图纸预览](portal/assets/ui/drawing.png) · [深色模式](portal/assets/ui/dark.png) · [手机](portal/assets/ui/mobile.png)。门户 GIF 已按 M26 界面重录（六帧带说明，474 KB）；旧的六阶段门禁录屏保留为 [hermod-flow-m25.gif](portal/assets/hermod-flow-m25.gif)。
- 测试：Canvas 43，八仓库合计 411（未改后端或契约）。

**M25-H — 端到端回归与发布准备（已完成）**

- 安装态单画布回归：需求编译为设计规格，随后经安装包生成真实原理图、4 × 2 PCB、42,325 B STEP、45,592 B 开放顶外壳与 native PlatformIO 固件工程。
- 六阶段门禁依次通过：提案、选型、电子（真实 ERC + DRC）、机械（按生成腔体做真实 BRep 容纳）、跨域、调试（门禁内真实 PlatformIO 构建）。画布到达 revision 18 `Proposed`，持久化 6 份门禁报告、0 决策、0 热点。
- 发布检查：八仓库 typecheck 通过；411 个确定性测试全绿；`validate-bundle` 无错误；`doctor` 为 `READY`（Node 25.4、DSH 0.2.2-rc.5、KiCad 10.0.8、CadQuery 2.8.0、PlatformIO 6.2.0）；八个包 `npm pack --dry-run` 均无 `client 2.js` 或 `__pycache__` 等杂项；包名/版本/许可/engines/repository 一致（0.1.0、Apache-2.0、Node ≥24.9.0）。
- 本里程碑未提交、未发布 npm。
- 测试：Heimdall 237、Thor 42、Magni 18、Canvas 43、Brokkr 17，八仓库合计 411。

**M25-G — 生成固件（已完成）**

- Brokkr 新增 `brokkr_generate_firmware`（`scripts/generate_firmware.py`）：把设计规格固件块映射为确定性 PlatformIO 工程（`platformio.ini`、入口源文件、`hermod.firmware.json`、README）。native 与 ESP32/ESP32-S3 的 C 目标分别使用 native/ESP-IDF；其他嵌入式目标使用 Arduino C++ 并报告 `languageAdjusted`。脚本不运行 PlatformIO；不支持的目标/语言返回结构化错误。
- Heimdall 新增 `hermod_generate_firmware` 与 `design.generate` 的 `artifact: "firmware"`：要求完整规格，在 `$DSH_HOME/hermod-designs/<canvas>/firmware` 生成，立即运行现有 `firmware.check`，只有通过的报告才写入 `firmwarePath`、`firmwareCheck`、`firmwareBuild{projectDir,environment}`、`design.firmware` 并清空 `firmwareBuildResult`，经 CAS 打回 `Draft`。失败映射为 `CANVAS_FIRMWARE_UNAVAILABLE` / `CANVAS_FIRMWARE_GENERATION_FAILED`，均不改 revision。设计规格新增 `native` / `host build` / `simulator` 目标识别。
- workspace 固件产物依据清单检查变为 `ready`；设计物化后、生成固件前出现 `generate-firmware` 下一动作，生成后现有 Brokkr 构建动作即可使用。Inspector 设计标签新增「生成固件」，显示工程路径、目标/环境、入口与清单结果。
- 安装态验证：native 需求生成 579 B 工程（4 个文件），清单检查通过，真实 `pio run` 474 ms 产出 `.pio/build/native/program` 33,432 B，workspace 固件产物 `ready`，画布 revision 2 `Draft`。
- 测试：Heimdall 237、Thor 42、Magni 18、Canvas 43、Brokkr 17，八仓库合计 411。

**M25-F — 生成外壳（已完成）**

- Magni 新增 `magni_generate_enclosure`（`scripts/generate_enclosure.py`）：导入真实板 STEP，围绕 BRep 包围盒构建矩形开放顶外壳（2 mm 壁、2 mm 底板、4 mm 间隙、四个 4 mm 支撑），腔体穿透顶面切出。外壳必须落在需求包络内，否则返回 `ENCLOSURE_ENVELOPE_TOO_SMALL` 并附所需尺寸，不写文件。
- Heimdall 新增 `hermod_generate_enclosure` 与 `design.generate` 的 `artifact: "enclosure"`：要求 `contract.stepPath` 与已编译包络，写入 `contract.enclosure{path,interior,outer,envelope,wallThicknessMm,clearanceMm,floorThicknessMm,supportCount,supports,fitsEnvelope,bytes,...}` 与 `contract.design.enclosure`，经 CAS 打回 `Draft`。失败映射为 `CANVAS_ENCLOSURE_GENERATION_FAILED`、`CANVAS_ENCLOSURE_ENVELOPE_TOO_SMALL`、`CANVAS_DESIGN_INCOMPLETE` 或 `CANVAS_DESIGN_UNAVAILABLE`，均不改 revision。
- 生成的 `interior` 写入 `contract.enclosure`，现有机械门禁（`magni_geometry_check` 容纳检查）无需改动即可消费。workspace 新增固定 `enclosure` 产物与 `generate-enclosure` 下一动作；Inspector 在 STEP 存在后提供「生成外壳」。
- 安装态验证：120 × 80 × 30 mm 包络内、70.32 × 58.16 × 1.52 mm 板 STEP 生成 45,592 B 外壳与 78.32 × 66.16 × 8.52 mm 腔体；CadQuery 2.8.0 容纳检查通过，revision 2 `Draft`；30 × 20 × 10 mm 包络返回 `CANVAS_ENCLOSURE_ENVELOPE_TOO_SMALL` 与所需 82.32 × 70.16 × 10.52 mm。
- 测试：Heimdall 230、Thor 42、Magni 18、Canvas 43，八仓库合计 402。

**M25-E — 包络感知 PCB 布局（已完成）**

- Thor `thor_generate_board` 读取 `spec.mechanical.envelope`，按确定性网格布局，保留 4 mm 外壳间隙与 8 mm 板边，选择面积最小的行列组合并把板居中到原点。无包络时原有单行输出逐字节保持不变。
- `design.board` 记录 `placement`、`columns`、`rows`、`fitsEnvelope` 与归一化 `envelope`；画布 Inspector 显示包络适配 `PASS · grid`。
- 无法容纳设计时 Thor 返回 `BOARD_ENVELOPE_TOO_SMALL`、Heimdall 返回 `CANVAS_BOARD_ENVELOPE_TOO_SMALL` 并附所需宽深，不写板文件、不改变 revision。
- 安装态验证：120 × 80 × 30 mm 需求生成 4 × 2 网格、板框 70.32 × 58.16 mm，DRC 0 error / 0 未连接；STEP 包围盒 70.32 × 58.16 × 1.52 mm，机械门禁按需求包络以 CadQuery 2.8.0 通过容纳检查，画布推进到 `Proposed`。
- 测试：Heimdall 223、Thor 42、Canvas 43，八仓库合计 393。

**M25-D — STEP 物化（已完成）**

- Heimdall 新增 `hermod_generate_step` 与带 `artifact: "step"` 的 `design.generate`：要求契约 `boardPath`，调用 Thor `exportStep`，写入绝对 `stepPath` 与 `contract.design.step{path,generatedAt,tool,library_version,bytes}`，经 CAS 打回 `Draft`。缺少板文件（`CANVAS_DESIGN_INCOMPLETE`）、Thor 缺失（`CANVAS_DESIGN_UNAVAILABLE`）或导出失败（`CANVAS_STEP_GENERATION_FAILED`）均不改变 revision。
- Thor `thor_export_step` 现在返回绝对 `resolvedOutputPath` 与 `bytes`。现有机械门禁经 Magni `magni_geometry_check` 消费该模型；workspace 依据 `design.step` 把 STEP 产物标为 `ready`。
- 画布 Inspector 新增「生成 STEP」，在契约携带 `boardPath` 前禁用，生成后显示 STEP 路径、工具与字节数。
- 安装态验证：42,634 B STEP 的 BRep 包围盒为 230.54 × 72.16 × 1.52 mm，在容纳它的测试外壳中通过 CadQuery 2.8.0 容纳检查，revision 4 且保持 `Draft`。按需求 120 × 80 × 30 mm 包络检查时，脚手架板报告 `OUT_OF_ENCLOSURE`。
- 测试：Heimdall 222、Thor 39、Canvas 43，八仓库合计 389。

**M25-C — PCB 物化（已完成）**

- Thor 新增 `thor_generate_board`（`scripts/generate_board.py`）：把同一份设计规格词汇映射为确定性的双层 `.kicad_pcb`——单行布局、通孔焊盘、F.Cu 竖直走线、按网络分配的 B.Cu 总线、过孔与 Edge.Cuts 矩形板框——再运行真实 `kicad-cli pcb drc`；error 级违规或未连接项使信封失败，warning 仅作为证据，缺少 KiCad 返回 `KICAD_MISSING`。
- Heimdall 新增 `hermod_generate_board` 与带 `artifact: "board"` 的 `design.generate`：只有 DRC 通过才写入 `boardPath` 与 `contract.design.board` 元数据，经 CAS 打回 `Draft`，原理图与 PCB 时间戳各自独立。失败（`CANVAS_BOARD_GENERATION_FAILED`、规格不完整、Thor 缺失）不改变 revision；workspace 依据 `design.board.drc.passed` 把 PCB 产物标为 `ready`。
- 画布产品 Inspector 在原理图生成旁新增「生成 PCB」，显示板文件路径、工具、元件/网络数与 DRC 警告。布局与布线是确定性脚手架，不是量产布局。
- 测试：Heimdall 215、Thor 39、Canvas 43，八仓库合计 382。
- 安装态验证：同一 DSH profile 生成 13,456 B 板文件，7 元件 / 5 网络 / 27 条走线 / 22 个过孔；真实 DRC 0 error / 0 未连接 / 7 条封装库 warning，revision 2→3 且保持 `Draft`，workspace 中原理图与 PCB 均为 ready。

**M25-B — 原理图物化（已完成）**

- Thor 新增 `thor_generate_schematic`（`scripts/generate_schematic.py`）：把设计规格支持范围内的词汇（电源输入、可选 3.3 V LDO、一个 MCU、I2C 传感器/显示、两个上拉电阻、地标志）映射为带内嵌符号与确定性 UUID 的 `.kicad_sch`，随后运行真实 `kicad-cli sch erc`；error 级违规令信封失败，warning 作为证据，缺少 KiCad 返回 `KICAD_MISSING`。
- Heimdall 新增 `hermod_generate_design` 与认证 `design.generate` RPC：先用 `buildDesignSpec` 编译契约，在调用 Thor 前拒绝必填缺口，只有 ERC 通过后才写入 `schematicPath` 与 `contract.design` 元数据，并通过 CAS 回到 `Draft`。失败（`CANVAS_DESIGN_INCOMPLETE` / `CANVAS_DESIGN_UNAVAILABLE` / `CANVAS_DESIGN_GENERATION_FAILED`）不改变 revision。
- 画布产品 Inspector 新增「设计生成」标签：读取只读规格、查看功能块与缺口、生成原理图，并在画布重载后显示路径、工具与警告数。
- 测试：Heimdall 208、Thor 36、Canvas 43，八仓库合计 372。
- 安装态验证：真实 DSH profile 生成 20,490 B 原理图（9 个功能块、0 个必填缺口），`kicad-cli sch erc` 报 0 error / 8 library warning，`design.generate` 使 revision 1→2 且保持 `Draft`，`canvas.schematic` 加载 7 元件 / 5 网络 / 23 条导线，DSH 重启后画布恢复。

**M25-A — 需求到设计规格编译器（已完成）**

- Heimdall 新增纯函数 `buildDesignSpec`（`src/design-spec.ts`），把结构化需求编译为功能块、选型类型、电源树、接口、机械包络、固件目标、产物计划与显式缺口。
- `hermod_generate_design_spec` 模型工具与认证 `design.spec` RPC 只读暴露规格；不伪造 KiCad/STEP/固件文件，不写 canvas revision。相机、电机、LoRa、蜂窝、以太网、工业总线、音频等不支持能力会成为 required gap，而不是被猜测。
- 测试：Heimdall 201，八仓库合计 361。这是编译器前端；M25-B 现已物化原理图。

**M24-D — Brokkr 证据的持久化回归修复（已完成）**

- 安装态重启测试暴露出潜伏缺陷：`parseSnapshot` 只接受 `thor`/`magni` 的执行器检查，任何跑过调试门禁（执行器 `brokkr`）的画布在重载时被静默跳过并告警。未跑门禁的两个画布能加载，但所有带设计树或调试门禁报告的画布在重启后消失。
- `isGateCheck` 改为按共享的 `EXECUTORS` 词汇（`thor`/`magni`/`brokkr`）校验；未知执行器仍被拒绝。新增两个回归测试覆盖 Brokkr 接受与未知执行器拒绝。
- 安装态验证：DSH 重启后 5 个画布（含 r19 六阶段演示）全部恢复，演示画布以 `Proposed`、0 决策、0 失败检查重新打开。测试：Heimdall 193，八仓库合计 353。

**M24-C — 六阶段端到端演示与门户素材（已完成）**

- 在全新 `hermod` profile（npm 安装 DSH 0.2.2-rc.5，八个 tarball 经 `install-beta` 装入）中录制完整六阶段流程：提案 → 选型 → 电子设计 → 机械设计 → 跨域校验 → 调试回流，使用真实 KiCad 10.0.8 与 CadQuery 2.8。
- 选型门禁先阻断并生成 2 个 CCS 决策节点；解答后把 `components` 与 `powerBudget` 写回契约。随后 ERC/DRC、BRep 几何、跨域与固件检查全部通过；画布最终 r19 `Proposed`，0 未决决策、0 失败检查。
- 产出 14 帧带步骤说明的 GIF 与 6 张关键帧 PNG，嵌入三语门户与 Bundle README。该录屏在 M26 界面导览替换门户首图后保留为 `docs/portal/assets/hermod-flow-m25.gif`（1.1 MB）。

**M24-B — 冷启动示例修复（已完成）**

- `examples/hello-hermod`：补上缺失的底部导线，R1/R2 的 2 脚连通；真实 KiCad 10.0.8 下 ERC 通过（此前报 `pin_not_connected`）。
- `contract.template.json`：`enclosure.interior` 改用执行器要求的 `{min,max}` 盒体格式（原 `{x,y,z}`）；`magni_geometry_check` 不再返回 `INVALID_GEOMETRY`。
- 修复后 Bundle 20 个测试与 `validate-bundle` 均通过。

**M24-A — MkDocs 三语门户（已完成）**

- 用 MkDocs Material 替换手写门户 HTML（`mkdocs.yml`、`mkdocs-static-i18n` 后缀结构、`hooks/i18n_links.py`）与三语首页（`docs/index.md` / `.zh.md` / `.fr.md`）；旧 `docs/portal/index*.html` 已退役。
- Pages 工作流移到可被 GitHub 识别的 `.github/workflows/pages.yml`（此前位于 `workflows/pages.yml`，从未运行）；根目录旧文件已删除。安装 `requirements-docs.txt`、用 MkDocs 构建并发布制品。
- `scripts/check-docs.py` 现校验 MkDocs 配置、三语首页、演示素材、工作流与相对链接。站点构建干净，嵌套页面间语言切换正常。

**M23-E — 实时变更推送（已完成）**

- Heimdall 新增只读长轮询 `canvas.watch({canvasId, since, timeoutMs?})`：本地写入通过 `#emit` 立即唤醒等待者；外部 revision 由服务端每 1 秒 `syncFromPersistence` 检测；revision 变化返回 `{changed:true, revision, state, stage, updatedAt}`，超时返回 `changed:false`。不写 revision、不发事件；插件卸载 `dispose()` 清理计时器并唤醒等待者。
- 画布客户端用 `canvas.watch` 替换 5 秒轮询：收到变更后拉取 `canvas.get`、刷新 workspace 与画布列表；断线 2 秒重试，卸载中止请求。
- 安装态验证：浏览器停留 r6，另一会话 `revise` 到 r7，111 ms 内页面更新并提示「已同步到 r7」，无控制台错误。
- 边界：长轮询基于 HTTP 请求而非 WebSocket；M30 新增需认证的 SSE 流，画布界面优先使用，同时保留该端点作回退；单服务器多进程变更仍依赖 1 秒检测。测试：Heimdall 191，八仓库合计 351。

**M23-D — 按行 CAS 与多进程写协调（已完成）**

- SQLite 保存改为按行 CAS：仅写 revision 变化的画布，`UPDATE ... WHERE id = ? AND revision = ?`；新行 INSERT，任一冲突整批回滚并抛 `CanvasCasConflictError`。`CanvasStore` 捕获后重新加载权威快照并返回 `CANVAS_REVISION_CONFLICT`，失败方本地改动不会覆盖赢家。
- 每个画布 RPC 在 `dispatchCanvas` 分发前调用 `syncFromPersistence()`：按 revision 采纳其他进程更高版本，丢弃外部删除的行；同步失败的瞬时错误保留内存状态。
- 两个真实 DSH 进程共享同一 SQLite：B 写入 r5，A 随后 `get` 看到 r5；A 用 r4 写入被拒（`CANVAS_REVISION_CONFLICT`），用 r5 重试成功到 r6；A 新建的画布对 B 可见。
- 边界：JSON 文件后端仍为单进程；SQLite 已能检测跨进程写冲突，但没有推送通知，客户端仍靠 5 秒轮询。测试：Heimdall 190，八仓库合计 350。

**M23-C — 存储迁移、备份与多进程评估（已完成）**

- `dsh-hermod-heimdall/scripts/migrate-store.mjs`：把 `hermod-canvases@1` JSON 导入 SQLite；`--dry-run` 只报告，目标非空需 `--force`，非法条目跳过并列出，写入后逐画布比对 revision/契约/历史，源 JSON 不修改。
- `backup-store.mjs`：`VACUUM INTO` 一致性备份并读回校验；目标存在需 `--force`；不联网、不上传。
- SQLite `save` 改为只 upsert、不删除未见画布（避免多进程互相清行）；`replaceAll` 仅供迁移。
- ADR 0001 补充多进程评估：当前同一画布跨进程为最后写入者获胜；候选方案为按行 CAS、变更集订阅与外部数据库，M23-D 优先按行 CAS。
- 验证：JSON 2 画布迁移 `verified=true`，重复迁移返回 `STORE_TARGET_NOT_EMPTY`；在线 SQLite 库备份 1 画布/16,384 B 并读回一致。测试：Heimdall 186，八仓库合计 346。

**M23-B — 单身份共享与多客户端同步（已完成）**

- 平台事实：DSH 0.2.2-rc.5 的 `Principal` 只有 `owner`，无法区分具体成员；按负责人决定先做单身份共享，所有持有 DSH token 的浏览器共享同一 SQLite 画布，actor/成员权限留待后续。
- 画布每 5 秒轮询只读 `canvas.list`（页面隐藏时暂停），发现当前画布 revision 变化后拉取 `canvas.get` 并自动重载；workspace 依赖 canvas revision 自动刷新，提示「检测到其他会话更新，已同步到 rN」。
- 轮询为 best-effort：请求失败保留本地快照；本地写操作后的 revision 通过 ref 同步，避免把自身更新误判为其他会话。
- 安装态验证：浏览器停留在 r2，另一会话 `revise` 到 r3，7 秒内页面自动更新为 r3 且出现同步提示，无控制台错误。
- 测试：Canvas 42（新增轮询同步用例），八仓库合计 338。

**M23-A — 共享画布存储骨架（SQLite，已完成）**

- 决策记录在 `docs/adr/0001-shared-canvas-sqlite.zh.md`：SQLite + `node:sqlite`，单服务器进程假设，revision CAS 保留在内存，多进程写协调列为后续工作。
- Heimdall 新增可插拔 `CanvasPersistence` 接口；`CanvasStore` 的 CAS/状态机不变，JSON 文件后端保留原子写入与 `.bak`。
- `SqliteCanvasPersistence`：`canvases(id, revision, state, stage, updated_at, snapshot)`，WAL、`synchronous=NORMAL`、`busy_timeout=5000`，每次变更一个 `BEGIN IMMEDIATE` 事务；非法行跳过并告警，损坏数据库抛 `CANVAS_STORE_INVALID` 并由插件降级为内存模式。
- 配置 `canvasBackend: file | sqlite`（默认 `file`）与 `canvasDatabasePath`（默认 `$DSH_HOME/hermod-canvases.sqlite`）；诊断包 `runtime.storePath` 反映当前后端。
- 安装态验证：SQLite profile 创建画布并 `revise`（r1→r2），表中 1 行；重启 DSH 后恢复画布、`note` 与 3 条历史。测试：Heimdall 178（新增 6 个 SQLite 用例），八仓库合计 337。

**M22-C — 固件验收脚本（已完成）**

- Bundle 新增 `scripts/acceptance.mjs`（`npm run acceptance`）：校验 `hermod.firmware.json` 的 language/target/entry/sources、相对路径安全与源文件存在性；可选读取 Brokkr 构建结果（`passed`、产物非空、路径存在、声明字节数一致，输出 SHA-256）与 Heimdall `firmware.check` 报告（`pinCheck` 无 mismatched/missing、`mcuRef` 一致）。
- 输出确定性 JSON（`hermod-acceptance@0.1.0`，`generatedAt` 可注入）与人类可读 PASS/FAIL 行；失败退出码 1，缺省输入只给出 warning。`validate-bundle` 将 acceptance 纳入脚本打包门禁。
- 验证：冷启动示例输出 3 项 PASS 与「未提供构建结果」warning；对 `/tmp/brokkr-native` 的真实 Brokkr 构建结果（`program` 33,432 B）验收通过并输出 SHA-256；单元测试覆盖缺失 manifest、越界路径、缺失源文件、构建失败、产物缺失/字节不符、引脚不一致与 mcuRef 冲突。
- 测试：Bundle 20，八仓库合计 331。

**M21-F — 知识飞轮度量可视化（已完成）**

- Heimdall 新增只读端点 `knowledge.metrics`：调用 Mimir 的 `recommendationStats`（`hermod-recommendation-stats@0.1.0`），返回总量/分档/目标/偏离/过期/分歧统计并做 JSON 归一化；Mimir 缺失或度量失败返回 `CANVAS_KNOWLEDGE_UNAVAILABLE`。不写 revision、不发事件、不读取画布。
- 画布顶部新增「知识飞轮」按钮与只读面板：采纳率、采纳/偏离数、过期与分歧目标、S/A 分档统计、按目标统计（含 `ageDays`/`stale`/`divergent`）与最近偏离列表；明确标注「只读，不参与推荐」。刷新重新拉取，收起隐藏。
- 安装态真实 DSH：`knowledge.metrics` 返回推荐 1 / 采纳 1（S 档 1/1，`sourcing · components`），调用前后 revision 1→1；UI 显示 `100%` 采纳率与目标明细，无控制台错误。
- 测试：Heimdall 172、Canvas 41，八仓库合计 326。

**M22-B — 固件门禁集成（已完成）**

- Heimdall `debug` 阶段新增证据规则 `brokkr`/`firmware`：契约提供 `firmwarePath` 时必检（`requiredWhenPresent`），清单/引脚检查通过后再按可选 `firmwareBuild`（`projectDir`/`environment`/`clean`/`timeoutSeconds`/`pioPath`）调用 Brokkr 构建；缺 PlatformIO 返回 `PIO_MISSING`，没有构建配置时 `buildSkipped` 注明原因。
- 新增 `firmware.build` 端点：读取契约 `firmwarePath` 与合并后的构建配置，通过 `hermodFirmware` 执行 `brokkr_firmware_build`，把 `firmwareCheck`、`firmwareBuildResult` 与构建配置在一次 CAS 中写回契约（Draft 打回 + `revised` 事件）；服务缺失返回 `CANVAS_FIRMWARE_UNAVAILABLE`，不静默放行。
- 工作区固件产物状态由检查与构建结果派生：检查失败或构建失败为 `failed`，检查通过且无构建记录为 `ready`，构建通过为 `ready`；下一动作新增「运行固件检查 / 运行固件构建 / 修复并重新构建固件」。
- 画布固件面板新增构建环境、`clean` 与「运行固件构建」，展示 `BUILD PASS`/`BUILD FAIL`、完成时间、`library_version`、产物与错误码。
- 真实 DSH：`native` 工程构建通过（`program` 33,432 B），debug 门禁 `brokkr` 证据通过并推进 `Proposed`，workspace 固件产物 `ready`；未声明环境返回 `ENVIRONMENT_NOT_FOUND`、门禁阻断并生成 Critical 热点。
- 测试：Heimdall 170、Canvas 40，其余仓库不变，八仓库合计 323。

**M22-A — 固件执行器 Brokkr 与 PlatformIO（已完成）**

- 新增第九个仓库 `dsh-hermod-brokkr`（固件执行器）：Node 只负责插件生命周期、参数校验与子进程 I/O，PlatformIO 调用与证据解析在 `scripts/*.py`；服务键 `hermodFirmware`，结果经 `hermod/executor-result`（`executor: "brokkr"`）回流 Kvasir。
- `brokkr_platformio_probe`：按 显式 `pioPath` → 插件配置 `platformIoPath` → `PLATFORMIO_PATH` → 仓库 `.venv` → `~/.platformio/penv` → PATH 的顺序定位 PlatformIO；显式路径不存在时直接返回 `PIO_MISSING`，不回退。
- `brokkr_firmware_build`：校验 `projectDir`/`platformio.ini`/`[env:*]` 与超时后，以 argv 列表执行 `pio run`（可选先 `-t clean`），禁用进度条与遥测，超时结束整个进程组；返回退出码、耗时、错误行、输出尾部与 `.pio/build/<env>` 固件产物（`firmware.bin/elf/hex`、`program`）。错误码 `PIO_MISSING` / `PROJECT_NOT_FOUND` / `CONFIG_MISSING` / `ENVIRONMENT_NOT_FOUND` / `INVALID_BUILD_INPUT` / `FIRMWARE_BUILD_FAILED` / `BUILD_TIMEOUT`。
- 本机在仓库 `.venv` 安装 PlatformIO Core 6.2.0（Python 3.14.7）；最小 `native` 工程 `pio run -e native` 13.0 s 通过，产物 `program` 33,432 B。安装态（profile tarball）再次通过探针与构建，产物一致。
- Bundle `cordis.patch.yml` 挂载 `hermod-brokkr`，依赖为 `^0.1.0`；`install-beta` 的包列表与 doctor 新增 PlatformIO 探测（缺失仅 warn，附平台修复命令）；CI 三平台矩阵，依赖 PlatformIO 的真实构建默认跳过。
- 测试：Brokkr 15、Bundle 15；Kvasir 为 `PIO_MISSING`/`FIRMWARE_BUILD_FAILED` 等新增确定性对策。

**M21-E — 知识飞轮度量（已完成）**

- Kvasir 的 `decision-resolved` 留痕在决策节点带推荐时写入 `recommendedOptionId` 与 `recommendationTier`，其余留痕结构不变。
- Mimir 新增纯函数 `computeRecommendationStats` 与工具 `mimir_recommendation_stats`：仅统计同时记录推荐与实际选择的决策留痕，返回总采纳/偏离与比率、按分档（S/A）、按目标（stage/field/code）的采纳率、`divergent`（同一目标出现多种选择）、`ageDays`/`stale`（默认 30 天，`now` 可注入）以及最近偏离列表。版本 `hermod-recommendation-stats@0.1.0`，只读、确定性。
- Heimdall 诊断包新增 `extras.recommendationStats`：Mimir 可用时内联同一度量，缺失时返回 `null`，不影响诊断导出。
- 真实 DSH：sourcing 门禁为 `components` 生成 `manual_supply` 推荐（S 档），按推荐解答后 Kvasir 落盘含 `refs.recommendedOptionId`/`recommendationTier` 的记录；安装态 Mimir 计算 1/1 采纳（`adoptionRate=1`），`canvas.diagnostics` 的 extras 同步包含该度量。
- 测试：Kvasir 12、Mimir 22、Heimdall 165。

**M21-C/D — 机械公差与电源直流分析（已完成）**

- Magni 新增 `magni_tolerance_check`（`scripts/tolerance_check.py`）：线性尺寸链最坏情况区间作为验收条件，RSS 区间作参考；输出逐尺寸公差占比与余量。失败码 `TOLERANCE_STACK_EXCEEDS_REQUIREMENT` / `INVALID_TOLERANCE`，置信度 high，无需 CAD。
- Thor 新增 `thor_dc_analysis`（`scripts/dc_analysis.py`）：每个电源轨按串联电阻与并联负载做集总直流分析，检查压降、逐负载电压窗口与电流预算；错误码 `RAIL_OVERCURRENT` / `LOAD_UNDERVOLTAGE` / `LOAD_OVERVOLTAGE` / `RAIL_COLLAPSE` / `INVALID_POWER_DC`，明确标注不覆盖瞬态/AC/SPICE。
- Heimdall 证据规则新增 `requiredWhenPresent`：契约提供 `mechanicalTolerance` / `powerDc` 时检查失败即阻断（`executor_failed` + `Critical` 热点），未提供则跳过；`EVIDENCE_CHECKS` 增加 `tolerance` 与 `dc`，worker 映射到对应服务方法。workspace 把 `dc` 证据挂到「供电与能源」域（无该域时回退产品根），`tolerance` 随 STEP 产物与机械卡展示。
- 真实 DSH：公差超差阻断（worst case [4.1,5.1] vs 需求 [4.5,4.9]），修正后通过并推进 `Proposed`；DC 通过（5 V、0.3 A、15 mΩ → 4.985 V），将 `maxCurrent` 降到 0.2 A 后 `RAIL_OVERCURRENT` 阻断并生成 `Critical` 热点。画布 STEP 证据卡显示两项检查，供电域证据卡显示 `thor_dc_analysis` FAIL，无控制台错误。
- 同时修复：编译后 `dcAnalysis` 分支的 Promise 未 `await` 导致 `invalid evidence envelope`（改为显式 if/else）。
- 测试：Heimdall 165、Thor 33、Magni 16，七仓库合计 299；无持久化 Schema 迁移（契约字段与证据词汇为增量）。

**M19-J — Windows 实机回归与 npm 发布准备（准备完成；未运行 / 未发布）**

- 新增跨平台 `scripts/toolchain-smoke.mjs`：探测 Node / Python / `kicad-cli` / CadQuery，调用 Thor `export_step.py`、`export_bom.py` 与 Magni `step_geometry.py` 做真实 KiCad/CadQuery 冒烟，最后运行 `doctor --json`；结果可写 JSON 制品。macOS 实机通过：KiCad 10.0.8、CadQuery 2.8.0、STEP 8894 B、BOM 2 行、BRep 加载通过、doctor 无 FAIL。
- 新增 `dsh-hermod/.github/workflows/windows-real-toolchain.yml`：仅 `workflow_dispatch`，检出七个仓库，在 `windows-latest` 安装 Chocolatey KiCad、Python 3.12 + CadQuery 2.8 与 DSH CLI，运行全部仓库套件与同一冒烟脚本。本轮**未提交、未推送、未触发**，Windows 实机结果仍待授权后产生。
- 七个包（Bundle + 六插件）补充 Apache-2.0 `LICENSE` 与 `package.json` `license` 字段；`npm pack` 自动包含 `LICENSE`。
- npm 发布前检查：7 个包名在 npmjs 均可用（HTTP 404）；`npm publish --dry-run --access public` 七个仓库全部通过（`latest`、public），依赖顺序 `thor → magni → mimir → kvasir → canvas → heimdall → bundle`。检查中发现并修复打包卫生问题：Thor tarball 曾带入 11 个本地 `scripts/__pycache__/*.pyc`（Thor/Magni 的 `files[]` 改为精确包含 `scripts/*.py`，因为 `files` 白名单下的目录不受 `.npmignore` 过滤），冒烟脚本改为在临时副本上读取示例板，避免 `kicad-cli` 生成 `.kicad_prl` 进入 Bundle 制品。本机未登录 npm，**未实际发布**。
- 测试：Bundle 15、Heimdall 163、Canvas 40，七仓库合计 295；`npm run validate` 无错误。

**M20-D — 跨画布选型回放（已完成）**

- Heimdall 新增只读 `selection.reviews.replay.plan`：按 `标题 + 选型类型` 对齐源/目标画布，逐卡返回 `copy` / `skip` 及原因——目标主选型锁定、选型类型不一致、源选型属性/端口快照不满足目标 `selectionConstraints`、已与源画布一致、目标缺卡。计划只读，不写 revision。
- 新增 `selection.reviews.replay.apply`：在目标画布 CAS 下一次性复制所有可回放卡片的主选型（保留源锁定状态、刷新 `boundAt` 与来源说明）与替代料，并追加 `choice:'sync'` 的 `selectionReviews` 留痕（`decisionId=sync:<sourceCanvasId>:<sourceCardId>`）；全部跳过时不写 revision，不复制源历史。
- 画布「复核对比」新增「预览回放」：展示逐卡计划与跳过原因，支持「回放到此卡」与「回放全部」，应用后自动刷新对比。
- 真实 DSH：目标主控单元 RP2040 → 源 ESP32-S3（revision 4→5、替代料 RP2040、`sync` 留痕、workspace 可见）；再次预览「已与源画布一致」且不写 revision；锁定与 `package=QFN-56` 约束分别返回跳过原因；UI 提示「已从对比画布回放 1 张卡片的选型」，无控制台错误。
- 测试：Heimdall 163、Canvas 40，七仓库合计 295；无持久化 Schema 迁移。

**M20-C — 批量撤销与跨画布复核对比（已完成）**

- Heimdall 新增 `selection.review.undo.batch`：显式 `cardIds` 时先统一校验，任一卡片锁定、主选型已变化或原主选型不再是替代料即整批拒绝；未指定时只处理仍可撤销的卡片，并在 `skipped[]` 返回跳过原因。
- 新增只读 `selection.reviews.compare`：按 `标题 + 选型类型` 对齐多个画布，返回 `selection` / `history` / `missing` 三类差异；不写 revision、不发事件。
- 画布 Dock 新增「可撤销切换 / 撤销全部切换」，顶部工作区栏新增「复核对比」面板（选择另一画布、展示各画布 MPN 与最近复核）。
- 真实 DSH：两卡切换后批量撤销 `undone=2`、`skipped=[]`，均恢复 ESP32-S3 并追加 undo；对比返回主控单元 `selection` 与通信接口 `missing` 两处差异，UI 正常，无控制台错误。
- 测试：Heimdall 160、Canvas 39，七仓库合计 291；无持久化 Schema 迁移。

**M20-B — 复核批量、撤销与历史（已完成）**

- Heimdall 新增 `selection.reviews`（逐卡历史、待处理节点、可撤销切换）、`selection.review.batch`（仅 keep/defer，switch 逐卡处理）与 `selection.review.undo`（仅撤销最近一次仍对应当前主选型的切换，要求已解锁并复用替代料晋升的硬约束复检）。
- 撤销写入 `choice:'undo'` 与 `undoesDecisionId`；`keep`/`switch`/`undo` 在没有未决复核时清除该卡的暂缓/自由方案 Warning 热点。workspace 节点新增只读 `selectionReviews[]`，画布选型面板展示历史与撤销，Dock 提供「全部保留 / 全部暂缓」。
- 真实 DSH：两卡待复核批量暂缓后 `pendingCount=0`、2 条 defer、2 个 Warning 热点；切换后 UI 撤销恢复 ESP32-S3、RP2040 回到替代料并追加 undo 记录，无控制台错误。
- 测试：Heimdall 158、Canvas 37，七仓库合计 287；无持久化 Schema 迁移。

**M20-A — 升级后选型复核闭环（已完成）**

- 升级 apply 后，若卡片已有主选型与替代料，Heimdall 自动生成 `selection-review.<cardId>` 决策节点：`keep`、`switch:<mpn>`（主选型锁定时不提供）、`defer`。
- 切换复用 `selection.alternate.promote` 的 Mimir 候选重取与卡片硬约束校验；不满足约束时在解答前拒绝，不会留下「已解答但未切换」的决策。
- 结果写入卡片契约 `selectionReviews[]`；`defer` 或自由方案生成 `selection-review.<cardId>` Warning 热点。workspace 把复核节点挂到所属卡片并作为最高优先级决策动作；模型工具与画布 RPC 共用同一服务路径。
- 真实 DSH：ESP32-S3→RP2040 切换 revision 13、原主选型回到替代料；另一画布 UI 点击暂缓后 `selectionReviews` 写入 `defer`、Warning 热点 +1，无控制台错误。
- 测试：Heimdall 155、Canvas 35，七仓库合计 282；无持久化 Schema 迁移（复核使用普通决策节点与自由形态卡片契约，新增历史原因 `selection-reviewed`）。

**M19-I — Linux 安装态回归与 Node 运行时门槛（已完成；Windows 待实机）**

- 发现并修复：`dsh@0.2.2-rc.5` 要求 **Node ≥ 24.9.0**，而 doctor/CI/文档仍按 Node 20/22。doctor 最低版本改为 24.9，七个 `package.json` 增加 `engines.node: ">=24.9.0"`，CI 与文档统一到 Node 24。
- 全新 Ubuntu 24.04 arm64 环境：Node 24.23.0、pnpm 9.15.9、DSH 0.2.2-rc.5、KiCad 10.0.8、CadQuery 2.8.0；七个 tarball 经 `install-beta` 装入全新 profile，`--dump-config` 展开六个 Hermod 插件，`doctor` 为 `ready:true`。
- 安装态真实 RPC：ERC + DRC 通过；Magni geometry 通过并返回 `cadquery=2.8.0`；制造包 4 Gerber、DFM 拼板 16 片、阻抗 53.5191 Ω、3591 B；交付清单 7 文件/4557 B；模拟报价 20 片 ¥3084.8/4 天；模拟下单 `SIM-…`；工程图 24 节点/51 边/12 个下一动作。
- 测试：Bundle 新增 Node 24.9 门槛用例，共 272 个测试（Bundle 15）。
- Windows 实机仍暂缓，由单元测试与 CI 矩阵覆盖。

**M19-H — Linux 实机回归（已完成；Windows 待实机）**

- 在 Ubuntu 24.04 arm64 容器中安装 Node 22.23.5、pnpm 9.15.9、Python 3.12.3、KiCad 10.0.8（官方 PPA）与 CadQuery 2.8.0（OCP 7.9.3.1），全部为本机真实安装。
- Linux 安装态回归发现 `dsh@0.2.2-rc.5` 要求 **Node ≥ 24.9.0**；已把 doctor、CI 与文档的版本下限从 Node 20/22 修正为 24.9，并在七个 `package.json` 增加 `engines.node`。
- 七个仓库 `install → typecheck → test → build` 全绿：Heimdall 146、Thor 32、Magni 15、Mimir 19、Kvasir 11、Canvas 34、Bundle 14，共 271 个测试；`validate` 通过。
- 真实工具链冒烟：STEP 导出 8926 B、BOM 1 行、Magni BRep 几何加载 2 个 STEP 并检出 1 处干涉；单件几何通过。`doctor` 对 KiCad/CadQuery/Bundle 三项 PASS。
- 过程中修复 Magni 测试在 `MAGNI_TEST_PYTHON` 下仍使用未定义 venv 路径的问题。
- 按用户决定，Windows 实机回归本轮暂缓：Windows 分支由单元测试（doctor 候选、venv 路径、`pnpm.cmd`、`file:` 归一化、`windowsHide`）与 CI 矩阵覆盖，真实 KiCad/CadQuery 实机验证列入下一步。

**M19-F — 全平台适配（已完成）**

- Thor 新增共享 `scripts/toolchain.py`：`KICAD_CLI_PATH` → `PATH` → 平台安装目录（macOS app bundle、Linux `/usr/bin`/`/snap/bin`、Windows `%ProgramFiles%\KiCad`）。
- Thor/Magni 默认解释器按平台选择（Windows `python`，其余 `python3`），`HERMOD_PYTHON` 覆盖；Bundle patch 不再写死 `python3`。
- `doctor` 探测跨平台 KiCad 与 venv（POSIX `.venv/bin/python`、Windows `.venv\Scripts\python.exe`），并按平台给出修复命令。
- `install-beta` 在 Windows 使用 `pnpm.cmd`；CI 工作流改为 ubuntu/macOS/windows 三平台矩阵，制品按平台命名。
- macOS 实机验证已由 M19-H 扩展到 Linux 容器实机；Windows 仍由 CI 矩阵覆盖，真实实机回归待完成。

**M19-E — 模拟板厂报价与下单（已完成）**

- Heimdall `src/board-house.ts`：可替换的 `BoardHouseAdapter`，默认 `SimulatedBoardHouse` 按板框、层数、数量与 `normal/express/economy` 场景确定性生成价格与交期。
- `manufacturing.quote` 读取 DFM 板框，写入 `contract.manufacturingQuote`；`manufacturing.order` 要求就绪包 + 交付清单 + 报价，以文件 SHA-256 组合指纹生成 `simulated` 回执并写入 `contract.manufacturingOrderReceipt`。
- 不联网、不上传、不产生真实订单；接口保留，真实板厂适配器需凭证与显式授权。
- 画布制造包 Inspector 新增模拟板厂区块（场景/数量/报价/下单/回执）。

**M19-D — DFM 与本地交付清单（已完成）**

- Thor `thor_check_dfm`：Edge.Cuts 闭合/尺寸、拼板排布与工艺边、IPC-2141 微带阻抗；只读本地文件。
- Heimdall 生成/复查时把 DFM 结果写入制造包记录，DFM 失败阻断就绪。
- `manufacturing.handoff` 生成 SHA-256 交付清单（板 + Gerber + 钻孔 + 坐标），`transport:'local'`，不上传板厂。
- 画布制造包 Inspector 展示 DFM 区块与「生成交付清单」。

**M19-C — 制造包与就绪门禁（已完成）**

- Thor `thor_export_manufacturing`：KiCad `pcb export gerbers/drill/pos`，返回 Gerber/钻孔/坐标文件清单与尺寸。
- Heimdall `manufacturing.generate`/`manufacturing.check`：从 `boardPath` 生成并写入 `contract.manufacturing`，按磁盘文件、Edge.Cuts、钻孔、坐标行数判定 READY/BLOCKED。
- 画布新增「制造包」产物与 Inspector 标签；BOM 缺口与 DRC 失败只作为 warning。
- 缺源/执行器缺失/导出失败均返回结构化错误且不改 revision。

**M19-B1 — 模拟供应商报价（已完成）**

- Mimir `quoteComponent` 提供与真实供应商一致的结构化报价；当前为确定性模拟器，五种场景：正常/缺货/涨价/长交期/无报价。
- Heimdall `quotes.refresh` 把报价写入主选型并由既有 BOM 规则重算库存/MOQ/交期风险；适配器缺失或失败返回 `CANVAS_QUOTES_UNAVAILABLE`。
- 画布 BOM 明细新增「模拟报价」场景下拉与「刷新报价」，连续刷新会采用返回快照的 revision。
- 实时立创 API 适配器仍待凭证配置，接口保持不变。

**M19-A2 — 固件引脚一致性（已完成）**

- `hermod.firmware.json` 支持可选 `mcuRef` 与 `pins[]{pin,net,function?}`。
- `firmware.check` 通过 Thor 原理图导出比对 MCU 引脚网络，返回 `pinCheck`。
- 错误码：MCU 缺失、引脚缺失、网络不一致、原理图缺失/不可用、重复引脚。
- 只做确定性比对，不执行构建命令。

**M19-A — 跨域一致性门禁（已完成）**

- `cross_domain` 阶段检查设计树连接的方向、类型、电压与协议。
- 契约 `powerBudget` 峰值电流与已绑定电源容量对照。
- 冲突生成 CCS 决策节点与 `Critical` 热点；新增只读 `hermod_check_cross_domain` 工具。
- 不推断自然语言；缺少选型快照或端口时记录“未检查”。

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
| Heimdall | `pnpm test` | 237 | ✅ |
| Canvas | `pnpm test` | 43 | ✅ |
| Thor | `pnpm test` | 42 | ✅ |
| Magni | `pnpm test` | 18 | ✅ |
| Mimir | `pnpm test` | 22 | ✅ |
| Kvasir | `pnpm test` | 12 | ✅ |
| Brokkr | `pnpm test` | 17 | ✅ |
| Bundle | `pnpm test` | 20 | ✅ |
| **合计** | | **411** | ✅ |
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
| 跨域一致性 | `hermod_check_cross_domain` + `cross_domain` 门禁 | ✅ 方向/类型/电压/协议/功率预算 |
| 固件引脚一致性 | `firmware.check` + `mcuRef`/`pins[]` | ✅ 与 Thor 原理图引脚/网络比对 |
| 模拟供应商报价 | `canvas.quotes.refresh` + 画布「刷新报价」 | ✅ 五种场景，BOM 风险实时重算 |
| 制造包 | `thor_export_manufacturing` + `canvas.manufacturing.*` | ✅ Gerber/钻孔/坐标与文件级就绪检查 |
| DFM / 交付清单 | `thor_check_dfm` + `canvas.manufacturing.handoff` | ✅ 板框/拼板/阻抗，SHA-256 本地清单 |
| 模拟板厂 | `canvas.manufacturing.quote/order` + 画布「模拟板厂」 | ✅ 确定性报价与模拟回执，不联网 |

## 真实 DSH 验证

- M16-D / M17-A/B/C：画布切换、搜索、历史、嵌套卡布局、升级 apply/defer、选型约束、固件检查均已在实际 DSH 进程中验证。
- M17-D 安装态：使用七个 tarball 安装到全新 DSH_HOME/profile，`--dump-config` 正确展开 `dsh-hermod` 的六个插件层，Web 服务正常启动；`doctor` 识别 profile、31 个画布与 `.bak` 备份。
- M17-D 诊断包：真实 DSH 中 `canvas.diagnostics` 返回 `hermod-diagnostics@1`（23 个工程图节点、200 条 Kvasir 留痕、指标），读取前后 revision 均为 14；画布「诊断包」按钮下载 JSON 成功，提示「仅保存在本机」，无控制台错误。
- M17-D 指标/备份：Proposal 门禁后 `gate.run` 写入 `hermod-metrics.jsonl`；`hermod-canvases.json.bak` 在持久化后存在且保留上一版快照。
- M18-A：真实 DSH 中「主控单元」解锁 → 添加 RP2040 替代料 → 晋升（rev 29→32），主选型变为 RP2040、ESP32 自动回退为替代料；BOM 2 行，CSV 409 B 且含 `ESP32-S3-WROOM-1-N8R8 (Espressif) [主控单元]`；画布「导出 CSV」真实下载成功，无控制台错误。
- M19-A：真实 DSH 中生成 17 卡模板，`电源分配` 绑定 TPS22918（5.5 V / 2 A）、`主控单元` 绑定 ESP32-S3（3.0–3.6 V），运行 `cross_domain` 门禁：检查 7 条连接、17/18 项通过，`5v-out → power-in` 报 `INTERFACE_VOLTAGE_MISMATCH`，画布保持 `Draft`，生成 1 个 `interfaces.<edgeId>` 决策节点（4 个选项）与 1 个 `Critical` 热点，无控制台错误。
- M19-A2：真实 DSH 中对 `hermod-connected.kicad_sch` 运行 `firmware.check`——`mcuRef=R1`、`pin 1 → Net-(R1-Pad1)` 时通过（`pinCheck` 1/1 匹配、1 个未声明引脚）；切换为期望 `WRONG_NET` 的 manifest 后返回 `FIRMWARE_PIN_NET_MISMATCH`（0/1 匹配、1 网络不一致），无控制台错误。
- M19-B1：真实 DSH 中 ESP32-S3（数量 1000）连续刷新模拟报价——缺货库存 500 / 交期 45 天 / ¥22.12（库存不足+交期过长），正常库存 2484 / 交期 6 天 / ¥18.43（风险清空），涨价 ¥55.29，无报价报 `NO_OFFER`；画布 BOM 明细连续切换无 revision 冲突，无控制台错误。
- M19-C：真实 DSH 中夹具板导出 4 Gerber（含 Edge.Cuts）/1 钻孔/1 坐标行（3353 B），就绪 READY；删除一个 Gerber 后复查 `MANUFACTURING_FILE_MISSING` 且保留 BOM warning；画布「制造包」Inspector 显示 READY/文件清单，无控制台错误。
- M19-F：真实 DSH（安装态 Bundle patch）中，Thor 的 ERC/DRC 与 Magni 的 CadQuery geometry 均通过共享 `toolchain.py` 正常执行：DRC 通过、geometry 通过并返回 `cadquery=2.8.0`；ERC 对故意含告警的夹具返回结构化 `ERC_ERROR`（执行成功，非脚本崩溃）。macOS `doctor` 自动定位 `/Applications/KiCad/.../kicad-cli` 与 Magni `.venv` 的 CadQuery 2.8。
- M19-E：真实 DSH 中就绪制造包报价 100 片加急 ¥225.15/片、合计 ¥22569、交期 2 天、拼板 16 片，写入 `contract.manufacturingQuote`；模拟下单返回 `SIM-700A6966`、包指纹 `62509511…` 并写入回执（`simulated`）；经济场景 ¥101.4/片、11 天。空画布报价与未报价下单均返回 `CANVAS_MANUFACTURING_NOT_READY`；画布经济场景报价 5 片 ¥661.6 并下单 `SIM-4485C0D7`，无控制台错误。
- M23-E：浏览器停留 r6，另一会话 `revise` 到 r7，`canvas.watch` 111 ms 返回变更，页面摘要与提示同步更新，无控制台错误。
- M23-D：两个 DSH 进程共享 SQLite——B 写入 r5 后 A 同步看到 r5；A 以 r4 写入返回 `CANVAS_REVISION_CONFLICT`，以 r5 重试成功到 r6；A 新建画布对 B 可见。
- M23-C：JSON 存储 2 个画布迁移到 SQLite（`verified=true`），重复迁移被 `STORE_TARGET_NOT_EMPTY` 拒绝；运行中的共享库 `VACUUM INTO` 备份 1 画布/16,384 B，读回校验通过，备份独立可查询。
- M23-B：浏览器停留在 r2 时另一会话 `revise` 到 r3，轮询在 7 秒内把页面更新为 r3 并显示「检测到其他会话更新，已同步到 r3。」，无控制台错误。
- M23-A：安装态 SQLite 后端创建画布并 `revise`（revision 1→2），WAL 数据库存在 1 行（snapshot 496 B）；重启 DSH 后恢复画布、`note` 与 3 条历史，`canvas.diagnostics` 的 `runtime.storePath` 指向 SQLite 文件。
- M22-C：`node scripts/acceptance.mjs --project /tmp/brokkr-native --build-result m22c-build.json` 对真实 `brokkr_firmware_build` 结果（native、`program` 33,432 B）返回全部 PASS 并输出 SHA-256；示例工程缺构建结果时给出 warning，失败路径由单元测试覆盖。
- M21-F：安装态 `knowledge.metrics` 返回 `100%` 采纳（S 档 1/1、`sourcing · components`），过期/分歧 0，调用前后 revision 1→1；画布「知识飞轮」面板显示采纳率、分档与目标，刷新与收起正常，无控制台错误。
- M22-B：真实 DSH 中 `firmwarePath=/tmp/brokkr-native`、`firmwareBuild{environment:'native',pioPath}`，`firmware.build` 返回 BUILD PASS（`program` 33,432 B），debug 门禁 `brokkr`/`firmware` 证据通过、画布推进 `Proposed`，workspace 固件产物 `ready`；改 `missing-env` 后返回 `ENVIRONMENT_NOT_FOUND`、门禁阻断并生成 Critical 热点；安装态 UI 「运行固件构建」显示 BUILD PASS 与产物，无控制台错误。
- M19-D：真实 DSH 中 20×20 mm 板框闭合、4×4=16 片/64%、53.52 Ω（目标 50±5）通过；交付清单 7 个文件/4319 B/SHA-256；目标改 75 Ω 后 `IMPEDANCE_OUT_OF_TOLERANCE`、节点 BLOCKED、交付清单 `CANVAS_MANUFACTURING_NOT_READY`，无控制台错误。

## 已知限制

1. **制造包不上传、订单为模拟**：M19-E 的报价/下单来自确定性模拟器（`SIMULATED_BOARD_HOUSE`），不会访问网络；真实下单/上传需板厂凭证与显式授权。
2. **候选池与报价均为本地/模拟数据**：候选属性来自本地种子缓存；「刷新报价」与制造包「模拟板厂」均调用确定性模拟器，五种场景价格/库存/交期为哈希生成，不代表真实供应商；绑定与采购前请人工核对。
3. **固件构建需本机 PlatformIO**：`firmware.build` 与 `debug` 阶段固件证据在清单/引脚检查通过后执行真实 `pio run`；PlatformIO 缺失返回 `PIO_MISSING`，不伪造构建结果；烧录/调试仍不暴露，需真实设备与显式授权。
4. **升级换料需人工点选**：M20-A 会在 apply 后自动生成选型复核（keep/switch/defer），但不会静默替换主选型；切换由工程师在复核中选择，并重新校验卡片硬约束。
5. **FEA/热为软约束**：结果带置信度（线性静力 medium、热 low），不能单独作为硬门禁。
6. **知识飞轮度量只覆盖可归因决策**：`knowledge.metrics` 只统计同时记录 Mimir 推荐与实际选择的 `decision-resolved` 留痕；自由文本或无推荐决策不计入采纳率，也不参与推荐。
7. **共享存储仍为单身份**：SQLite 后端支持多客户端同步与跨进程按行 CAS，但 DSH 当前只有 owner principal，尚无成员权限与用户归属；JSON 文件后端仍为单进程，默认后端仍是本地 JSON。
8. **npm registry 已上线**：八个包 0.1.0 已发布到 npm（`latest`）；内测仍可通过本地 tarball + `pnpm.overrides` 安装。
9. **平台验证**：macOS 与 Linux（Ubuntu 24.04 arm64 容器）均已用真实 KiCad 10.0.8 + CadQuery 2.8 完成全量回归；Windows 已接入 CI 三平台矩阵与跨平台工具链定位，但尚未在真实 Windows 机器上实机回归。
10. **画布交互**：拖拽使用 HTML5 dataTransfer，暂不支持触屏手势与 pointer 坐标拖拽。
11. **跨域检查边界**：只使用显式端口与选型快照，不解析自然语言；机械安装孔/连接器禁区尚未接入；一张卡只有一个主选型，无法推断同一电源卡不同输出端口的具体电压。固件引脚按原理图符号引脚编号/名称精确匹配，不支持别名表。
12. **生成的原理图、PCB 与 STEP 是确定性脚手架**：M25-B/C/D 能物化 ERC 干净的原理图、DRC 干净的双层板与真实板 STEP，但尚未达到数据手册或量产级：具体 MPN 与引脚映射仍来自选型，布局布线不优化面积/阻抗/热行为（M25-E 已让板适配需求包络，但尚未优化密度）。M25-F 已围绕板生成确定性开放顶外壳，但仍是脚手架壳体（无上盖、连接器开孔或热设计），固件已能生成并对 native 目标离线构建，但嵌入式目标仍依赖 PlatformIO 平台包，且生成的程序是脚手架。0.1.0 包已发布到 npm。

## 下一阶段（建议）

1. 在 M30 SSE 推送之上支持离线编辑（如需双向流再引入 WebSocket 传输）；成员 token/权限待 DSH 多 principal 能力。
2. M19-B2：立创/Mouser 实时报价与库存同步（需凭证与缓存失效策略；M19-B1 的模拟适配器已固定接口）。
3. M19-G：真实板厂适配器（凭证、上传授权、真实订单回执）与更多工艺规则（阻抗测试条、拼板 V-cut）；M19-E 的 `BoardHouseAdapter` 接口保持不变。
4. M19-J：Windows 实机安装回归（真实 KiCad/CadQuery）；注册表发布与签名。
