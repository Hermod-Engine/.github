# Guide: environmental sensor node

[English](environment-sensor-node.md) · [中文](environment-sensor-node.zh.md) · [Français](environment-sensor-node.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

This guide builds an indoor environmental node with USB Type-C, I²C temperature, humidity, pressure and IMU sensing, a ventilated enclosure and native firmware. It reflects what M35 and M36 added to the generator vocabulary.

## Requirement

```json
{
  "requirement": {
    "name": "Environment Node",
    "useCase": "Indoor temperature, humidity and barometric pressure monitoring with vibration awareness.",
    "form": "120x80x30 mm ABS enclosure",
    "power": "USB 5 V, 0.5 A",
    "interfaces": "I2C sensor bus and USB Type-C service port.",
    "constraints": { "firmware": "native" }
  }
}
```

Keep the envelope at least 120×80×30 mm for this part count; the generator uses a deterministic 6×2 grid for 11 components and reports `BOARD_ENVELOPE_TOO_SMALL` with the required dimensions if the envelope is too small.

## What the design specification contains

- Blocks: `power-input`, `power-regulation`, `mcu`, `sensor-temperature`, `sensor-humidity`, `sensor-pressure`, `sensor-imu`, `usb`, `enclosure`, `mounting`, `firmware`.
- Interfaces: `usb` (connector + MCU D-/D+), `i2c` (MCU + all four sensors), `mechanical`.
- Firmware pins: 1 `+3V3`, 2 `GND`, 3 `SDA`, 4 `SCL`, 5 `USB_DM`, 6 `USB_DP`.
- I²C device table: temperature `0x48`, humidity `0x40`, pressure `0x76`, IMU `0x68`.
- USB descriptor skeleton: class `cdc` (default for sensor data), product name from the requirement.
- Enclosure ventilation: 5 slots per wall on `left`, `right` and `back` (2×8 mm nominal, clipped to wall height).

## Generate and check

Generate schematic, PCB, STEP, enclosure and firmware from the product inspector as in the [quick start](quickstart-10-minutes.md). Real results from the current toolchain:

- **Schematic**: 12 components, USB connector `J1` with D-/D+ wired to the MCU, 0 ERC errors (library warnings are evidence only).
- **Board**: 11 components, 7 nets, envelope-aware grid placement, USB connector on the front edge, 0 DRC errors and 0 unconnected items.
- **STEP**: exported automatically when you generate STEP from the board.
- **Enclosure**: open-top shell with the front USB opening and 15 ventilation slots; the generated cavity passes the real B-rep containment check.
- **Firmware**: `include/hermod_board.h`, `include/hermod_usb_descriptor.h`, `include/hermod_usb_descriptor.h` (CDC 115200 8N1) and a 6-file PlatformIO project. Native builds print one frame per tick:

```text
HERMOD_FRAME v1 seq=0 usb=cdc product="Environment Node" samples=temperature=24.00;humidity=48.00;pressure=1013.20;imu=0.00
```

## Verify the firmware locally

```bash
node node_modules/dsh-hermod/scripts/acceptance.mjs --project <firmware project> --output <captured stdout>
```

The acceptance script checks the manifest, `hermod-frame@1` declaration in source/header and the captured frames (sequence, USB class/product, sample keys for temperature, humidity, pressure and IMU; display devices are excluded).

## Notes and limits

- I²C addresses and ventilation slots are deterministic scaffold defaults recorded in `assumptions`; confirm them against the selected parts and enclosure requirements.
- Sensor samples in the native template are deterministic demo values, not real I²C reads. Wire your sensor driver into the generated table without changing the protocol shape.
- The enclosure supports connector openings and ventilation slots; other mounting features (threaded inserts, screws) are not generated yet.
