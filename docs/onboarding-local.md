# Install Hermod locally

[English](onboarding-local.md) · [中文](onboarding-local.zh.md) · [Français](onboarding-local.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Pre-release: `dsh-hermod@0.2.0` and its seven plugins are on npm; the latest pre-release build can also be installed from local tarballs.

This guide gets you from a clean machine to a working local design workspace: a DSH profile with the Hermod canvas, real KiCad and CadQuery checks, and optional PlatformIO builds. Everything runs locally — Hermod never uploads canvases, traces, metrics or diagnostics.

Already know the drill? Jump to [Quick start](#quick-start) at the end, or continue with the [10-minute walkthrough](guides/quickstart-10-minutes.md) and [Troubleshooting](troubleshooting.md).

## What you need

| Component | Version | Why it matters |
| --- | --- | --- |
| Node.js | 24 LTS, minimum 24.9.0 | Runtime required by DSH 0.2.2-rc.5 and the plugins |
| pnpm | 9 | Installs the DSH profile packages |
| DSH | `0.2.2-rc.5` | DeepSeek Harness CLI and web app |
| KiCad | `10.0.8` | Real ERC/DRC, schematic/PCB generation, BOM, netlist, STEP and manufacturing exports |
| CadQuery | `2.8` | Real B-rep checks, enclosure generation, meshes and mechanical drawings |
| PlatformIO | 6.x (optional) | Real firmware builds; without it, firmware manifests and templates still work |

KiCad, CadQuery and PlatformIO are optional for exploring the canvas, but Hermod reports a structured missing-tool error (`KICAD_MISSING`, `CADQUERY_MISSING`, `PIO_MISSING`) instead of pretending a check passed.

## Step 1 — Prepare the tools

### Node.js, pnpm and DSH

```sh
node --version   # must be >= 24.9.0
pnpm --version   # 9.x
npm install -g @deepseek-ai/dsh@0.2.2-rc.5
dsh --version
```

### KiCad

Install KiCad 10.0.8 and make sure `kicad-cli --version` works. Hermod looks for it in this order: explicit tool parameter → `KICAD_CLI_PATH` → `PATH` → platform install directory.

| Platform | Typical location |
| --- | --- |
| macOS | `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli` |
| Linux | `/usr/bin/kicad-cli`, `/snap/bin/kicad-cli` |
| Windows | `C:\Program Files\KiCad\10.0\bin\kicad-cli.exe` |

If yours is elsewhere:

=== "macOS / Linux"

    ```sh
    export KICAD_CLI_PATH="/path/to/kicad-cli"
    ```

=== "Windows PowerShell"

    ```powershell
    $env:KICAD_CLI_PATH = "C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
    ```

### CadQuery

A dedicated virtual environment is recommended. Hermod uses `HERMOD_PYTHON` when set, otherwise `python3` on macOS/Linux and `python` on Windows.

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

### PlatformIO (optional)

Install PlatformIO Core into a virtual environment or the standard `~/.platformio/penv`, and point Hermod at the executable:

```sh
python3 -m venv ~/.hermod-pio
~/.hermod-pio/bin/pip install platformio
export PLATFORMIO_PATH="$HOME/.hermod-pio/bin/pio"
"$PLATFORMIO_PATH" --version
```

## Step 2 — Install Hermod

### Option A — from npm (0.2.0)

```sh
dsh --profile hermod --from-default-profile web --dump-config
dsh plugin --profile hermod add -w dsh-hermod@0.2.0
export DSH_HOME="$HOME/.dsh"
export HERMOD_PYTHON="$HOME/.hermod-py/bin/python"      # from Step 1
export PLATFORMIO_PATH="$HOME/.hermod-pio/bin/pio"      # optional
dsh --profile hermod
```

### Option B — from local tarballs (latest pre-release build)

The eight packages are the bundle (`dsh-hermod`) plus seven plugins: heimdall, thor, magni, brokkr, mimir, kvasir and canvas. If you received a `dist/` directory, skip to the install command.

```sh
mkdir -p dist
for repo in dsh-hermod-heimdall dsh-hermod-thor dsh-hermod-magni \
            dsh-hermod-brokkr dsh-hermod-mimir dsh-hermod-kvasir \
            dsh-hermod-canvas dsh-hermod; do
  (cd "$repo" && pnpm install && npm pack --pack-destination ../dist)
done
```

Install into a DSH profile. The installer merges the existing profile manifest, pins each plugin to its local tarball and runs `pnpm install` once:

```sh
export DSH_HOME="$HOME/.dsh"
node dsh-hermod/scripts/install-beta.mjs --tarballs ./dist --profile hermod
```

Preview the change without writing anything:

```sh
node dsh-hermod/scripts/install-beta.mjs --tarballs ./dist --profile hermod --dry-run --json
```

## Step 3 — Verify and start

```sh
# Preflight: Node, DSH, KiCad, CadQuery, PlatformIO, DSH_HOME, storage, disk
node node_modules/dsh-hermod/scripts/doctor.mjs

# Create a sample project that passes electrical, mechanical and firmware checks
node node_modules/dsh-hermod/scripts/sample.mjs --to ~/hermod-sample

# Launch the web app, then open Hermod from the left sidebar
dsh --profile hermod
```

`doctor` prints a pass/warn/fail list with a fix command for anything missing. Only hard blockers (for example Node below 24.9 or an unwritable DSH home) are `FAIL`; optional tools are `WARN`.

## Step 4 — Take your first design through

1. **Open Hermod** in the left sidebar and create a canvas (or paste the sample `contract.json` from `~/hermod-sample` into the product inspector).
2. **Describe the product** in the requirement form: what it does, how it is powered, interfaces, enclosure size. Hermod compiles the requirement into a design specification with explicit gaps for unsupported requests.
3. **Generate artifacts** from the product inspector's design tab: schematic, PCB, STEP, enclosure and firmware. Each step returns a real file path, evidence and warnings; a failing check never overwrites the canvas revision.
4. **Review evidence and decisions.** Run the electrical, mechanical and cross-domain gates. Missing fields appear as decision cards with options and a free-text escape hatch; failures create risk hotspots with error codes.
5. **Extend or debug.** Bind components from the candidate pool, add alternates and simulated quotes, export manufacturing files, record debug findings and apply upgrade proposals.

The [cold-start checklist](cold-start-checklist.md) turns this into a concrete acceptance run.

## Step 5 — Your data, backups and diagnostics

Hermod stores its data locally under `$DSH_HOME` (default `~/.dsh`):

- **Canvases**: `hermod-canvases.json` by default, with a `.bak` copy before each save; optionally SQLite (`canvasBackend: sqlite`, `$DSH_HOME/hermod-canvases.sqlite`) for shared/team use.
- **Traces and metrics**: `kvasir-traces.jsonl`, `hermod-metrics.jsonl`, `mimir-promotions.json`.
- **Generated designs**: `$DSH_HOME/hermod-designs/<canvas>/`.
- **Diagnostics**: the 「诊断包」 button in the canvas exports a local JSON with snapshot, workspace projection, metrics and traces. It is never uploaded automatically.

Create a verified local backup before upgrading, and restore it later:

```sh
node node_modules/dsh-hermod/scripts/backup-profile.mjs --out ~/hermod-backup
node node_modules/dsh-hermod/scripts/restore-profile.mjs --backup ~/hermod-backup --dry-run
```

Add `--include-designs` to include generated designs, and `--force` only when you intend to overwrite existing targets. The backup contains a SHA-256 `manifest.json` and is verified before any restore write.

Migrate or back up a SQLite canvas store:

```sh
node node_modules/dsh-hermod-heimdall/scripts/migrate-store.mjs \
  --source ~/.dsh/hermod-canvases.json --db ~/.dsh/hermod-canvases.sqlite
node node_modules/dsh-hermod-heimdall/scripts/backup-store.mjs \
  --db ~/.dsh/hermod-canvases.sqlite --out ~/.dsh/hermod-canvases.backup.sqlite
```

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| `KICAD_MISSING` | Install KiCad 10.0.8 or set `KICAD_CLI_PATH`; confirm `kicad-cli --version` |
| `CADQUERY_MISSING` | Install CadQuery 2.8 in the venv and point `HERMOD_PYTHON` at that interpreter |
| `PIO_MISSING` | Install PlatformIO Core and set `PLATFORMIO_PATH`, or omit firmware builds |
| `CANVAS_BOARD_ENVELOPE_TOO_SMALL` | Increase the enclosure envelope in the requirement; the error reports the minimum width/depth |
| `CANVAS_REVISION_CONFLICT` | Another session updated the canvas; the UI reloads the latest revision — retry the action |
| `FIRMWARE_SCHEMATIC_MISSING` | Generate the schematic before generating firmware so its pin contract can be cross-checked |

**Windows notes**: use PowerShell; the installer invokes `pnpm.cmd` and normalizes `file:` paths; Python subprocesses hide their console window. **Linux notes**: distro KiCad is usually in `/usr/bin`; Flatpak/Snap users can set `KICAD_CLI_PATH`.

## Quick start

```sh
export DSH_HOME="$HOME/.dsh"
export HERMOD_PYTHON="$HOME/.hermod-py/bin/python"
export PLATFORMIO_PATH="$HOME/.hermod-pio/bin/pio"
dsh --profile hermod
```

Still stuck? Attach `doctor --json` and the diagnostics bundle to [beta feedback](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml). See also [Error codes](errors.md), [Status & limits](status.md) and the [documentation portal](index.md).
