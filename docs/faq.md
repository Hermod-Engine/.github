# Frequently asked questions

[English](faq.md) · [中文](faq.zh.md) · [Français](faq.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

Short answers to the questions people most often ask. See [How it works](how-it-works.md) for the underlying mechanisms and [Status & limits](status.md) for what is verified.

## What is Hermod?

Hermod is a mechatronics design copilot that runs inside DeepSeek Harness (DSH). You describe a product requirement, and it generates real KiCad schematics and PCBs, STEP and enclosure geometry, and PlatformIO firmware projects — then checks each artifact with the real toolchain (ERC, DRC, B-rep, build) before anything leaves your machine.

## Is it free and open source?

Hermod is published under the Apache-2.0 license and is currently at pre-release version `0.2.0` on npm. The toolchains it drives (KiCad, CadQuery, PlatformIO) are themselves open source.

## Does Hermod replace my EDA / CAD tools?

No. Hermod uses KiCad and CadQuery as the underlying tools and is a **copilot, not a replacement** for professional engineering review. The generated artifacts are a verified starting point; they still warrant review by an engineer before production.

## Can I trust a model that says "done"?

No — and neither does Hermod. A model's statement is never treated as a checkpoint result. Every gate runs a real, deterministic check (KiCad ERC/DRC, CadQuery B-rep containment, PlatformIO build) and returns a structured evidence envelope with `passed`, `evidence`, `library_version` and `errors`. See [How it works](how-it-works.md).

## Does my data leave my machine?

No. Canvases, traces, metrics and diagnostic bundles are stored under your local DSH home directory. Hermod performs no network requests, no file uploads and no real orders. Diagnostics bundles are assembled locally and never uploaded automatically.

## Are the supplier and board-house quotes real?

No. Component data is a local seed pool, and supplier quotes, board-house quotes and orders are **deterministic local simulations** with clearly-marked scenarios. They are useful for risk modeling and workflow practice, not for placing real orders.

## What do I need to install?

Node ≥ 24.9, DeepSeek Harness `0.2.2-rc.5`, KiCad `10.0.8`, CadQuery `2.8` and, optionally, PlatformIO. The `doctor` script checks every prerequisite and prints a fix command for anything missing. See [Local installation](onboarding-local.md).

## Which platforms are supported?

macOS, Linux and Windows. Every repository runs a three-platform CI matrix, and the installers and tool discovery are platform-aware (`kicad-cli` lookup, `python3` vs `python`, `pnpm.cmd` on Windows). See [Status & limits](status.md).

## How do I report a bug or give feedback?

Use the [beta feedback template](https://github.com/Hermod-Engine/.github/issues/new?template=beta-feedback.yml) and attach the diagnostics bundle — it contains the canvas snapshot, workspace projection, metrics and local traces without leaving your machine. See [Troubleshooting](troubleshooting.md) for common first steps.

## Where do I start?

The [10-minute quick start](guides/quickstart-10-minutes.md) takes a requirement through all six checkpoints. For a deeper explanation of the mechanisms, read [How it works](how-it-works.md).
