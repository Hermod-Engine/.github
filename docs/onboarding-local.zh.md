# 本机安装 Hermod

[English](onboarding-local.md) · [中文](onboarding-local.zh.md) · [Français](onboarding-local.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> 预发布：`dsh-hermod@0.2.0` 及七个插件已发布到 npm；最新预发布构建也可通过本地 tarball 安装。

本指南带你从一台干净的机器走到可用的本地设计工作区：一个装有 Hermod 画布、真实 KiCad 与 CadQuery 检查以及可选 PlatformIO 构建的 DSH profile。所有内容都在本机运行——Hermod 从不上传画布、留痕、指标或诊断包。

已经熟悉流程？直接跳到文末[快速开始](#快速开始)，或继续阅读[10 分钟快速上手](guides/quickstart-10-minutes.zh.md)与[故障排查](troubleshooting.zh.md)。

## 准备工作

| 组件 | 版本 | 作用 |
| --- | --- | --- |
| Node.js | 24 LTS，最低 24.9.0 | DSH 0.2.2-rc.5 与插件运行时要求 |
| pnpm | 9 | 安装 DSH profile 依赖 |
| DSH | `0.2.2-rc.5` | DeepSeek Harness CLI 与 Web 应用 |
| KiCad | `10.0.8` | 真实 ERC/DRC、原理图/PCB 生成、BOM、网表、STEP 与制造导出 |
| CadQuery | `2.8` | 真实 B-rep 检查、外壳生成、网格与机械图纸 |
| PlatformIO | 6.x（可选） | 真实固件构建；没有它仍可生成固件清单与模板 |

只浏览画布时 KiCad、CadQuery 与 PlatformIO 不是必需的，但 Hermod 在缺失时会返回结构化错误（`KICAD_MISSING`、`CADQUERY_MISSING`、`PIO_MISSING`），不会假装检查通过。

## 第 1 步——准备工具

### Node.js、pnpm 与 DSH

```sh
node --version   # 必须 >= 24.9.0
pnpm --version   # 9.x
npm install -g @deepseek-ai/dsh@0.2.2-rc.5
dsh --version
```

### KiCad

安装 KiCad 10.0.8，确认 `kicad-cli --version` 可用。Hermod 的查找顺序为：显式工具参数 → `KICAD_CLI_PATH` → `PATH` → 平台默认安装目录。

| 平台 | 常见位置 |
| --- | --- |
| macOS | `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli` |
| Linux | `/usr/bin/kicad-cli`、`/snap/bin/kicad-cli` |
| Windows | `C:\Program Files\KiCad\10.0\bin\kicad-cli.exe` |

如果安装在别处：

=== "macOS / Linux"

    ```sh
    export KICAD_CLI_PATH="/path/to/kicad-cli"
    ```

=== "Windows PowerShell"

    ```powershell
    $env:KICAD_CLI_PATH = "C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
    ```

### CadQuery

建议使用独立虚拟环境。Hermod 优先使用 `HERMOD_PYTHON`，否则 macOS/Linux 用 `python3`，Windows 用 `python`。

=== "macOS / Linux"

    ```sh
    python3 -m venv ~/.hermod-py
    ~/.hermod-py/bin/pip install "cadquery==2.8.0"
    export HERMOD_PYTHON="$HOME/.hermod-py/bin/python"
    "$HERMOD_PYTHON" -I -c "import cadquery; print(cadquery.__version__)"
    ```

=== "Windows PowerShell"

    ```powershell
    py -3 -m venv $HOME\.hermod-py
    $HOME\.hermod-py\Scripts\pip install "cadquery==2.8.0"
    $env:HERMOD_PYTHON = "$HOME\.hermod-py\Scripts\python.exe"
    & $env:HERMOD_PYTHON -I -c "import cadquery; print(cadquery.__version__)"
    ```

### PlatformIO（可选）

把 PlatformIO Core 安装到虚拟环境或默认的 `~/.platformio/penv`，并告诉 Hermod 可执行文件位置：

```sh
python3 -m venv ~/.hermod-pio
~/.hermod-pio/bin/pip install platformio
export PLATFORMIO_PATH="$HOME/.hermod-pio/bin/pio"
"$PLATFORMIO_PATH" --version
```

## 第 2 步——安装 Hermod

### 方案 A——从 npm 安装（0.2.0）

```sh
dsh --profile hermod --from-default-profile web --dump-config
dsh plugin --profile hermod add -w dsh-hermod@0.2.0
export DSH_HOME="$HOME/.dsh"
export HERMOD_PYTHON="$HOME/.hermod-py/bin/python"      # 来自第 1 步
export PLATFORMIO_PATH="$HOME/.hermod-pio/bin/pio"      # 可选
dsh --profile hermod
```

### 方案 B——从本地 tarball 安装（最新预发布构建）

八个包包括 Bundle（`dsh-hermod`）与七个插件：heimdall、thor、magni、brokkr、mimir、kvasir、canvas。如果已经拿到 `dist/` 目录，直接跳到安装命令。

```sh
mkdir -p dist
for repo in dsh-hermod-heimdall dsh-hermod-thor dsh-hermod-magni \
            dsh-hermod-brokkr dsh-hermod-mimir dsh-hermod-kvasir \
            dsh-hermod-canvas dsh-hermod; do
  (cd "$repo" && pnpm install && npm pack --pack-destination ../dist)
done
```

安装到 DSH profile：安装器会合并现有 profile manifest，把每个插件固定到本地 tarball，并只运行一次 `pnpm install`：

```sh
export DSH_HOME="$HOME/.dsh"
node dsh-hermod/scripts/install-beta.mjs --tarballs ./dist --profile hermod
```

只预览、不写入：

```sh
node dsh-hermod/scripts/install-beta.mjs --tarballs ./dist --profile hermod --dry-run --json
```

## 第 3 步——检查并启动

```sh
# 预检：Node、DSH、KiCad、CadQuery、PlatformIO、DSH_HOME、存储与磁盘
node node_modules/dsh-hermod/scripts/doctor.mjs

# 生成可通过电子、机械与固件检查的示例工程
node node_modules/dsh-hermod/scripts/sample.mjs --to ~/hermod-sample

# 启动 Web 应用，然后在左侧栏打开 Hermod
dsh --profile hermod
```

`doctor` 会输出 pass/warn/fail 列表，并对缺失项给出修复命令。只有硬阻断（例如 Node 低于 24.9 或 DSH home 不可写）才是 `FAIL`，可选工具缺失为 `WARN`。

## 第 4 步——完成你的第一个设计

1. **打开 Hermod**：在左侧栏进入 Hermod 并新建画布（也可以把 `~/hermod-sample` 中的 `contract.json` 粘贴到产品 Inspector）。
2. **描述产品**：在需求表单中填写用途、供电、接口与外壳尺寸。Hermod 会把需求编译为设计规格，并对不支持的能力给出明确缺口。
3. **生成产物**：在产品 Inspector 的「设计生成」标签依次生成原理图、PCB、STEP、外壳与固件。每一步都返回真实文件路径、证据与警告，检查失败不会覆盖画布 revision。
4. **查看证据与决策**：运行电子、机械与跨域门禁。缺失字段会变成带选项与自由输入的决策卡，失败会生成带错误码的风险热点。
5. **选型或调试**：从候选池绑定器件，添加替代料与模拟报价，导出制造文件，记录调试发现并应用升级建议。

可以按[冷启动清单](cold-start-checklist.zh.md)逐项确认首次体验。

## 第 5 步——数据、备份与诊断

Hermod 把数据保存在本机 `$DSH_HOME`（默认 `~/.dsh`）：

- **画布**：默认 `hermod-canvases.json`，每次保存前保留 `.bak`；团队共享可选 SQLite（`canvasBackend: sqlite`、`$DSH_HOME/hermod-canvases.sqlite`）。
- **留痕与指标**：`kvasir-traces.jsonl`、`hermod-metrics.jsonl`、`mimir-promotions.json`。
- **生成的设计**：`$DSH_HOME/hermod-designs/<canvas>/`。
- **诊断包**：画布顶部的「诊断包」按钮导出本地 JSON，包含快照、工作区投影、指标与留痕，不会自动上传。

升级前创建可校验的本地备份，需要时再恢复：

```sh
node node_modules/dsh-hermod/scripts/backup-profile.mjs --out ~/hermod-backup
node node_modules/dsh-hermod/scripts/restore-profile.mjs --backup ~/hermod-backup --dry-run
```

加 `--include-designs` 可包含生成的设计，只有确定要覆盖现有目标时才加 `--force`。备份内含 SHA-256 `manifest.json`，恢复写入前会逐一校验。

迁移或备份 SQLite 画布库：

```sh
node node_modules/dsh-hermod-heimdall/scripts/migrate-store.mjs \
  --source ~/.dsh/hermod-canvases.json --db ~/.dsh/hermod-canvases.sqlite
node node_modules/dsh-hermod-heimdall/scripts/backup-store.mjs \
  --db ~/.dsh/hermod-canvases.sqlite --out ~/.dsh/hermod-canvases.backup.sqlite
```

## 常见问题

| 现象 | 排查 |
| --- | --- |
| `KICAD_MISSING` | 安装 KiCad 10.0.8 或设置 `KICAD_CLI_PATH`，确认 `kicad-cli --version` |
| `CADQUERY_MISSING` | 在虚拟环境安装 CadQuery 2.8，并把 `HERMOD_PYTHON` 指向该解释器 |
| `PIO_MISSING` | 安装 PlatformIO Core 并设置 `PLATFORMIO_PATH`，或暂不运行固件构建 |
| `CANVAS_BOARD_ENVELOPE_TOO_SMALL` | 增大需求中的外壳包络；错误会给出所需的最小宽深 |
| `CANVAS_REVISION_CONFLICT` | 另一个会话更新了画布；界面会重载最新 revision，重试即可 |
| `FIRMWARE_SCHEMATIC_MISSING` | 先生成原理图再生成固件，以便交叉校验引脚契约 |

**Windows 说明**：在 PowerShell 中运行；安装器会调用 `pnpm.cmd` 并归一化 `file:` 路径，Python 子进程会隐藏控制台窗口。**Linux 说明**：发行版 KiCad 通常在 `/usr/bin`；Flatpak/Snap 用户可设置 `KICAD_CLI_PATH`。

## 快速开始

```sh
export DSH_HOME="$HOME/.dsh"
export HERMOD_PYTHON="$HOME/.hermod-py/bin/python"
export PLATFORMIO_PATH="$HOME/.hermod-pio/bin/pio"
dsh --profile hermod
```

仍无法启动？把 `doctor --json` 与诊断包附到[内测反馈](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml)。另见[错误码与处理](errors.zh.md)、[状态与边界](status.zh.md)与[文档门户](index.zh.md)。
