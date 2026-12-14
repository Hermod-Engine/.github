# Hermod Local Beta Installation Guide

[English](onboarding-local.md) · [中文](onboarding-local.zh.md) · [Français](onboarding-local.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Pre-release: Hermod 0.1.0 is published on npm (`dsh-hermod@0.1.0` plus seven plugin packages); the beta can still install from local tarballs.

This guide is for the cold-start beta: **each tester uses their own DSH profile**, with same-version tarballs; data and logs are stored only on the local machine. Hermod never uploads canvases, debug records or metrics.

Want to see the target state first? The [portal home](index.md) has a current M26 interface-tour GIF plus a link to the earlier six-stage recording made with real KiCad 10.0.8 and CadQuery 2.8.

## 0. Version anchors

| Component | Target version | Notes |
|---|---|---|
| Node.js | 24 LTS (≥ 24.9.0) | DSH 0.2.2-rc.5 and the plugin runtime; below 24.9 is marked unsupported by npm |
| pnpm | 9 | Used by the profile installer |
| DSH | `0.2.2-rc.5` | Paired with `@deepseek-ai/dsh-tools@0.2.2-rc.5` |
| KiCad | `10.0.8` | `kicad-cli` must be on the PATH |
| CadQuery | `2.8` | A separate venv is recommended, pointed to via `HERMOD_PYTHON` |

```sh
node --version && pnpm --version
npm i -g @deepseek-ai/dsh@0.2.2-rc.5
dsh --version
```

## 1. Prepare the toolchain

### KiCad

Install KiCad 10.0.8 and confirm that `kicad-cli --version` works. Hermod's lookup order is
`KICAD_CLI_PATH` → `PATH` → platform install directory, so usually no PATH changes are needed:

- **macOS**: `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`
- **Linux**: `/usr/bin/kicad-cli`, `/snap/bin/kicad-cli`
- **Windows**: `%ProgramFiles%\KiCad\10.0\bin\kicad-cli.exe` (probed according to the actual version)

To use a custom install location, set:

```sh
# macOS / Linux
export KICAD_CLI_PATH="/path/to/kicad-cli"
```
```powershell
# Windows PowerShell
$env:KICAD_CLI_PATH = "C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
```

### CadQuery

Hermod's Thor/Magni prefer `HERMOD_PYTHON`; otherwise they use `python` on Windows and `python3` on macOS/Linux. A separate venv is recommended:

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

Verify:

```sh
"$HERMOD_PYTHON" -I -c "import cadquery; print(cadquery.__version__)"
```
```powershell
& $env:HERMOD_PYTHON -I -c "import cadquery; print(cadquery.__version__)"
```

## 2. Obtain the tarballs

The beta packages are produced by `npm pack` in each of the eight repositories: the Bundle plus seven plugins (Heimdall, Thor, Magni, Brokkr, Mimir, Kvasir, Canvas). If you received an already-packaged directory, skip to step 3.

In the source workspace, run:

```sh
mkdir -p dist
for repo in dsh-hermod-heimdall dsh-hermod-thor dsh-hermod-magni \
            dsh-hermod-brokkr dsh-hermod-mimir dsh-hermod-kvasir \
            dsh-hermod-canvas dsh-hermod; do
  (cd "$repo" && pnpm install && npm pack --pack-destination ../dist)
done
```

`prepack` builds `lib/` first, so tarballs always contain the latest code along with the executors' `scripts/` and Mimir's `knowledge/`.

## 3. Install into the local profile

### Option A — from the npm registry (0.1.0)

The eight packages are published on npm. Create a profile from the shipped web template and add the bundle; DSH records `dsh-hermod` in `dsh.profile.bundles` automatically:

```sh
dsh --profile hermod --from-default-profile web --dump-config
dsh plugin --profile hermod add -w dsh-hermod@0.1.0
export DSH_HOME="$HOME/.dsh"
export HERMOD_PYTHON="$HOME/.hermod-py/bin/python"      # CadQuery venv from section 1
export PLATFORMIO_PATH="$HOME/.platformio/penv/bin/pio" # optional; firmware builds
dsh --profile hermod
```

The npm packages do not bundle KiCad, CadQuery or PlatformIO; install them as described in section 1. For the tarball installer, see Option B below.

### Option B — from local tarballs


The installer merges (rather than overwrites) the existing profile manifest, pins each plugin to the local tarball with `pnpm.overrides`, then runs `pnpm install` once:

```sh
export DSH_HOME="$HOME/.dsh"
node dsh-hermod/scripts/install-beta.mjs \
  --tarballs ./dist \
  --profile hermod
```

If you have already extracted the Bundle, you can also run from the Bundle directory:

```sh
node scripts/install-beta.mjs --tarballs /path/to/dist --profile hermod
```

Preview without writing to disk:

```sh
node scripts/install-beta.mjs --tarballs /path/to/dist --profile hermod --dry-run --json
```

Start after installation:

```sh
dsh --profile hermod
```

Open the DSH Web UI in your browser and enter the Hermod design canvas from the left sidebar.

## 4. Self-check

```sh
cd "$DSH_HOME/profiles/hermod"
node node_modules/dsh-hermod/scripts/doctor.mjs
```

The output shows `PASS`/`WARN`/`FAIL`:

- `FAIL`: Node too old, DSH_HOME not writable, canvas storage corrupted — must be fixed first.
- `WARN`: KiCad/CadQuery/DSH CLI/profile missing — the canvas can still start, but the corresponding gate returns a structured `KICAD_MISSING` / `CADQUERY_MISSING`.

Machine-readable output:

```sh
node node_modules/dsh-hermod/scripts/doctor.mjs --json > doctor.json
```

## 5. Sample project (Golden Path)

```sh
cd "$DSH_HOME/profiles/hermod"
node node_modules/dsh-hermod/scripts/sample.mjs --to "$HOME/hermod-sample"
```

The script copies the sample to the target directory and resolves all paths in `contract.json` to absolute paths. Then, in the canvas:

1. Create a canvas; on the product node → "Requirements", fill in name/purpose/constraints.
2. Product node → "Contract": paste `~/hermod-sample/contract.json` and save.
3. In the contract tab, run the Proposal / Sourcing / Electrical / Mechanical gates in order.
4. In the electrical stage, generate schematic/PCB drawings; in the mechanical stage, generate STEP and the mechanical drawing; for the firmware artifact, run the manifest check and build.
5. In the sample directory, run `node node_modules/dsh-hermod/scripts/acceptance.mjs --project "$HOME/hermod-sample/firmware"` for deterministic acceptance (you can attach the Brokkr build result and the `firmware.check` report).
6. Export a check result once with "Diagnostics bundle" to confirm the whole chain is reproducible.

The sample contains:

- `board/board.kicad_sch`: a KiCad schematic that passes ERC
- `board/board.kicad_pcb`: a KiCad PCB that passes DRC
- `mechanical/part-a.step`: STEP for Magni's geometry check
- `firmware/`: `hermod.firmware.json` manifest + C source files
- `contract.json`: the complete contract with resolved absolute paths

## 6. Data, metrics and backup

| Path | Content | Upload |
|---|---|---|
| `$DSH_HOME/hermod-canvases.json` | Canvases, contracts, decisions, gate reports, debug sessions | No |
| `$DSH_HOME/hermod-canvases.json.bak` | Previous canvas snapshot | No |
| `$DSH_HOME/hermod-metrics.jsonl` | Local gate/event metrics (rotated to `.1` at 5 MB) | No |
| `$DSH_HOME/kvasir-traces.jsonl` | Level-B debug traces | No |
| `$DSH_HOME/mimir-promotions.json` | B → P → A promotion records | No |

The `.bak` is refreshed before each successful canvas persistence. If the main file is corrupted, DSH refuses to overwrite it and disables persistence for this session; stop DSH first and check whether `.bak` can be recovered (back it up yourself before copying it back over the main file).

## 7. Diagnostics bundle

The "Diagnostics bundle" button at the top of the canvas downloads a JSON containing:

- the current canvas snapshot (contract, decisions, hotspots, gate reports, history)
- the read-only engineering drawing projection
- the canvas list, runtime information, storage paths
- the most recent 200 local metrics and Kvasir traces

The report is generated locally in the browser; Hermod never uploads it. **Before sharing, review the real paths, debug symptoms and evidence in the file, and redact as needed.**

## 8. Feedback

- Use the [beta feedback template](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml).
- Attach the `doctor --json` output and the diagnostics bundle; do not attach the full `node_modules`.
- If a gate fails, include the stage, check name, error code and `library_version`.

## 9. FAQ

**`KICAD_MISSING`**: `kicad-cli` is not on the PATH. Restart DSH after fixing it.

**`CADQUERY_MISSING`**: `HERMOD_PYTHON` is not set or the venv does not have CadQuery installed. Verify with `python -I -c "import cadquery"`.

**`CANVAS_STORE_INVALID`**: the canvas JSON is corrupted. Back it up first, then inspect `.bak`; do not delete unknown files.

**`CANVAS_REVISION_CONFLICT`**: another window has written to the canvas. The canvas automatically reloads the authoritative snapshot; just retry the current operation.

**DSH version mismatch**: Hermod is pinned to `0.2.2-rc.5`. Confirm the plugin version range before upgrading DSH.
