# Hermod 本机内测安装指南

[English](onboarding-local.md) · [中文](onboarding-local.zh.md) · [Français](onboarding-local.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> 预发布：Hermod 0.1.0 已发布到 npm（`dsh-hermod@0.1.0` 及七个插件包）；内测仍可通过本地 tarball 安装。

本指南面向冷启动内测：**每位测试者使用自己的 DSH profile**，同一版本 tarball，数据与日志只保存在本机。Hermod 不会上传画布、调试记录或指标。

想先看目标状态？[门户首页](index.zh.md)提供当前 M26 界面导览 GIF，并链接到在真实 KiCad 10.0.8 与 CadQuery 2.8 环境录制的旧六阶段录屏。

## 0. 版本锚点

| 组件 | 目标版本 | 说明 |
|---|---|---|
| Node.js | 24 LTS（≥ 24.9.0） | DSH 0.2.2-rc.5 与插件运行时；低于 24.9 会被 npm 标记为不支持 |
| pnpm | 9 | profile 安装器使用 |
| DSH | `0.2.2-rc.5` | 与 `@deepseek-ai/dsh-tools@0.2.2-rc.5` 配套 |
| KiCad | `10.0.8` | `kicad-cli` 必须在 PATH |
| CadQuery | `2.8` | 建议独立 venv，通过 `HERMOD_PYTHON` 指向 |

```sh
node --version && pnpm --version
npm i -g @deepseek-ai/dsh@0.2.2-rc.5
dsh --version
```

## 1. 准备工具链

### KiCad

安装 KiCad 10.0.8，并确认 `kicad-cli --version` 可用。Hermod 的查找顺序是
`KICAD_CLI_PATH` → `PATH` → 平台安装目录，因此通常无需改 PATH：

- **macOS**：`/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`
- **Linux**：`/usr/bin/kicad-cli`、`/snap/bin/kicad-cli`
- **Windows**：`%ProgramFiles%\KiCad\10.0\bin\kicad-cli.exe`（按实际版本探测）

自定义安装位置时设置：

```sh
# macOS / Linux
export KICAD_CLI_PATH="/path/to/kicad-cli"
```
```powershell
# Windows PowerShell
$env:KICAD_CLI_PATH = "C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
```

### CadQuery

Hermod 的 Thor/Magni 优先使用 `HERMOD_PYTHON`，否则 Windows 用 `python`、macOS/Linux 用 `python3`。建议独立 venv：

```sh
# macOS / Linux
python3 -m venv ~/.hermod-py
~/.hermod-py/bin/pip install "cadquery==2.8.0"
export HERMOD_PYTHON="$HOME/.hermod-py/bin/python"
```
```powershell
# Windows PowerShell
py -3 -m venv $HOME\.hermod-py
$HOME\.hermod-py\Scripts\pip install "cadquery==2.8.0"
$env:HERMOD_PYTHON = "$HOME\.hermod-py\Scripts\python.exe"
```

验证：

```sh
"$HERMOD_PYTHON" -I -c "import cadquery; print(cadquery.__version__)"
```
```powershell
& $env:HERMOD_PYTHON -I -c "import cadquery; print(cadquery.__version__)"
```

## 2. 取得 tarball

内测包由八个仓库分别 `npm pack` 生成：Bundle + 七个插件（Heimdall、Thor、Magni、Brokkr、Mimir、Kvasir、Canvas）。若你拿到的是已打包目录，跳到第 3 步。

在源码工作区执行：

```sh
mkdir -p dist
for repo in dsh-hermod-heimdall dsh-hermod-thor dsh-hermod-magni \
            dsh-hermod-brokkr dsh-hermod-mimir dsh-hermod-kvasir \
            dsh-hermod-canvas dsh-hermod; do
  (cd "$repo" && pnpm install && npm pack --pack-destination ../dist)
done
```

`prepack` 会先构建 `lib/`，因此 tarball 总是包含最新代码与执行器 `scripts/`、Mimir `knowledge/`。

## 3. 安装到本机 profile

### 方案 A — 从 npm registry 安装（0.1.0）

八个包已发布到 npm。从内置 web 模板创建 profile 并添加 Bundle，DSH 会自动把 `dsh-hermod` 写入 `dsh.profile.bundles`：

```sh
dsh --profile hermod --from-default-profile web --dump-config
dsh plugin --profile hermod add -w dsh-hermod@0.1.0
export DSH_HOME="$HOME/.dsh"
export HERMOD_PYTHON="$HOME/.hermod-py/bin/python"      # 第 1 节的 CadQuery venv
export PLATFORMIO_PATH="$HOME/.platformio/penv/bin/pio" # 可选；固件构建
dsh --profile hermod
```

npm 包不包含 KiCad、CadQuery 或 PlatformIO，请按第 1 节安装。使用本地 tarball 安装器请见下方方案 B。

### 方案 B — 从本地 tarball 安装


安装器会合并（而不是覆盖）已有 profile manifest，把每个插件用 `pnpm.overrides` 固定到本地 tarball，然后执行一次 `pnpm install`：

```sh
export DSH_HOME="$HOME/.dsh"
node dsh-hermod/scripts/install-beta.mjs \
  --tarballs ./dist \
  --profile hermod
```

如果你已经解压 Bundle，也可以从 Bundle 目录运行：

```sh
node scripts/install-beta.mjs --tarballs /path/to/dist --profile hermod
```

先预览而不写盘：

```sh
node scripts/install-beta.mjs --tarballs /path/to/dist --profile hermod --dry-run --json
```

安装后启动：

```sh
dsh --profile hermod
```

浏览器打开 DSH Web UI，左侧栏进入 Hermod 设计画布。

## 4. 自检

```sh
cd "$DSH_HOME/profiles/hermod"
node node_modules/dsh-hermod/scripts/doctor.mjs
```

输出 `PASS`/`WARN`/`FAIL`：

- `FAIL`：Node 过旧、DSH_HOME 不可写、画布存储损坏——必须先修复。
- `WARN`：KiCad/CadQuery/DSH CLI/profile 缺失——画布仍可启动，但对应门禁会返回结构化 `KICAD_MISSING` / `CADQUERY_MISSING`。

机器可读输出：

```sh
node node_modules/dsh-hermod/scripts/doctor.mjs --json > doctor.json
```

## 5. 示例工程（Golden Path）

```sh
cd "$DSH_HOME/profiles/hermod"
node node_modules/dsh-hermod/scripts/sample.mjs --to "$HOME/hermod-sample"
```

脚本会把示例复制到目标目录，并把 `contract.json` 中的路径全部解析为绝对路径。然后在画布：

1. 新建画布，产品节点 →「需求」填写名称/用途/约束。
2. 产品节点 →「契约」粘贴 `~/hermod-sample/contract.json`，保存。
3. 依次在契约标签运行 Proposal / Sourcing / Electrical / Mechanical 门禁。
4. 电子阶段生成原理图/PCB 图纸，机械阶段生成 STEP 与机械图，固件产物运行清单检查与构建。
5. 在示例目录运行 `node node_modules/dsh-hermod/scripts/acceptance.mjs --project "$HOME/hermod-sample/firmware"` 做确定性验收（可附 Brokkr 构建结果与 `firmware.check` 报告）。
6. 用「诊断包」导出一次检查结果，确认整条链路可复现。

示例包含：

- `board/board.kicad_sch`：ERC 可通过的 KiCad 原理图
- `board/board.kicad_pcb`：DRC 可通过的 KiCad PCB
- `mechanical/part-a.step`：Magni 几何检查用 STEP
- `firmware/`：`hermod.firmware.json` 清单 + C 源文件
- `contract.json`：已解析绝对路径的完整契约

## 6. 数据、指标与备份

| 路径 | 内容 | 上传 |
|---|---|---|
| `$DSH_HOME/hermod-canvases.json` | 画布、契约、决策、门禁报告、调试会话 | 否 |
| `$DSH_HOME/hermod-canvases.json.bak` | 上一版画布快照 | 否 |
| `$DSH_HOME/hermod-metrics.jsonl` | 门禁/事件本地指标（5 MB 轮转为 `.1`） | 否 |
| `$DSH_HOME/kvasir-traces.jsonl` | B 级调试留痕 | 否 |
| `$DSH_HOME/mimir-promotions.json` | B → P → A 晋升记录 | 否 |

画布每次成功持久化前会刷新 `.bak`。若主文件损坏，DSH 会拒绝覆盖并禁用本次会话持久化；先停止 DSH，检查 `.bak` 是否可以恢复（复制回主文件前请自行备份）。

## 7. 诊断包

画布顶部「诊断包」按钮会下载一个 JSON，包含：

- 当前画布快照（契约、决策、热点、门禁报告、历史）
- 只读工程图投影
- 画布列表、运行时信息、存储路径
- 最近 200 条本地指标与 Kvasir 留痕

报告在浏览器本地生成，Hermod 不会上传。**分享前请检查文件中的真实路径、调试现象与证据，并按需脱敏。**

## 8. 反馈

- 使用 [内测反馈模板](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml)。
- 附上 `doctor --json` 输出与诊断包；不要附完整 `node_modules`。
- 若门禁失败，请注明阶段、检查名、错误码与 `library_version`。

## 9. 常见问题

**`KICAD_MISSING`**：`kicad-cli` 不在 PATH。修复后重启 DSH。

**`CADQUERY_MISSING`**：`HERMOD_PYTHON` 未设置或 venv 未安装 CadQuery。用 `python -I -c "import cadquery"` 验证。

**`CANVAS_STORE_INVALID`**：画布 JSON 损坏。先备份，再检查 `.bak`；不要删除未知文件。

**`CANVAS_REVISION_CONFLICT`**：另一个窗口已写入画布。画布会自动重载权威快照，重试当前操作即可。

**DSH 版本不匹配**：Hermod 固定面向 `0.2.2-rc.5`。升级 DSH 前先确认插件版本范围。
