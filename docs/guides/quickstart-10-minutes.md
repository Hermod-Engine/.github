# Quick start: requirement to verified design in 10 minutes

[English](quickstart-10-minutes.md) · [中文](quickstart-10-minutes.zh.md) · [Français](quickstart-10-minutes.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

This walkthrough builds a USB temperature sensor from a written requirement, generates real schematic, PCB, STEP, enclosure and firmware artifacts, and walks the six checkpoints to `Proposed`. Everything runs locally; no file is uploaded.

> Pre-release: run this against `dsh-hermod@0.1.0` or a newer local build. If the workspace is not installed yet, follow [Local installation](../onboarding-local.md) first.

## What you need

- A DSH profile with the Hermod bundle loaded and `doctor` reporting READY (see [Local installation](../onboarding-local.md)).
- KiCad 10.0.8, CadQuery 2.8 (optional for exploration) and PlatformIO 6.x for the native build.
- A text editor only to copy the requirement below.

## Step 1 — Create a canvas and paste the requirement

Open DSH, choose **Hermod** in the sidebar, create a new canvas and open the product node. Paste this requirement JSON into the requirement/contract editor:

```json
{
  "requirement": {
    "name": "USB Temperature Sensor",
    "useCase": "USB sensor reporting temperature to a host.",
    "form": "100x80x25 mm ABS enclosure",
    "power": "USB Type-C 5 V, 0.5 A",
    "interfaces": "USB Type-C data port and I2C temperature sensor.",
    "constraints": { "firmware": "native" }
  }
}
```

Hermod compiles it into a design specification: power input, 3.3 V regulation, one MCU, a temperature sensor, a USB data interface, enclosure and mounting. Unsupported capabilities would be listed as explicit gaps instead of guessed.

## Step 2 — Generate the design artifacts

Open the product inspector **Design generation** tab and read the specification first. Then generate in order, checking each result:

1. **Schematic** — real KiCad file with ERC run during generation; expect 0 ERC errors.
2. **PCB** — envelope-aware grid layout with real DRC; expect 0 DRC errors and 0 unconnected items.
3. **STEP** — board STEP exported from the PCB.
4. **Enclosure** — CadQuery open-top shell around the board STEP with the USB connector opening; it must fit the 100×80×25 mm envelope.
5. **Firmware** — PlatformIO project with pin contract, USB CDC descriptor header and I²C device table.

Every generation writes the contract path, returns the canvas to `Draft` and emits a revision history entry. Failures keep the previous revision unchanged and show a structured error code.

## Step 3 — Walk the six checkpoints

Run the gates in order from the workspace or product inspector:

| Stage | What it proves |
| --- | --- |
| Proposal | Requirement and design tree are complete |
| Sourcing | Selections and BOM are present |
| Electronics | Real ERC and DRC pass on the generated files |
| Mechanical | The board fits inside the generated enclosure cavity (real B-rep) |
| Cross-domain | Port directions, voltages, protocols and budgets agree |
| Debug | Firmware manifest, pin contract against the schematic, and the native build pass |

A passing gate returns structured evidence and advances the canvas; a failing gate keeps the canvas in `Draft` and creates a risk hotspot or decision card. Fix the reported cause and re-run.

## Step 4 — Verify locally

From the installed bundle, run the deterministic checks:

```bash
node node_modules/dsh-hermod/scripts/doctor.mjs
node node_modules/dsh-hermod/scripts/acceptance.mjs --project <firmware project directory>
```

To verify the native frame output, capture stdout of the built program and pass it with `--output`:

```bash
<pio build artifact> > /tmp/hermod-stdout.txt
node node_modules/dsh-hermod/scripts/acceptance.mjs --project <firmware project directory> --output /tmp/hermod-stdout.txt
```

The acceptance script checks the manifest, optional build/check reports, the `hermod-frame@1` protocol and the captured frames (`seq`, `usb`, `product`, sample keys).

## Step 5 — Save and continue

- Export a diagnostic bundle from the canvas header if you need to report an issue.
- Back up your local data before upgrading: `node node_modules/dsh-hermod/scripts/backup-profile.mjs --out <empty-dir>`.
- Continue in the [USB sensor guide](usb-sensor-device.md), [environmental node guide](environment-sensor-node.md) or [manufacturing handoff guide](manufacturing-handoff.md).

If a step blocks, consult [Troubleshooting](../troubleshooting.md) and the [error catalog](../errors.md).
