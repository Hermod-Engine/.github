# Guide: USB sensor device

[English](usb-sensor-device.md) · [中文](usb-sensor-device.zh.md) · [Français](usb-sensor-device.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

This guide builds a USB sensor dongle: USB Type-C data interface, MCU, I²C temperature sensor, USB CDC or HID descriptor header, native firmware frames, and an enclosure with a front USB opening.

## Requirement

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

An envelope of 100×80×25 mm fits the 8-component board; 80×50×20 mm is too small and returns `BOARD_ENVELOPE_TOO_SMALL`.

### CDC or HID?

- USB data is detected from non-power wording (name, use case, interfaces). Pure `USB 5 V` power does not create a USB data interface.
- Default class is `cdc` (virtual COM sensor frames).
- Include words such as `hid`, `human interface`, `keyboard`, `mouse`, `键盘` or `鼠标` to select `hid`.
- The product name comes from the requirement name (fallback `Hermod USB Sensor`).

## Generated artifacts

- **Schematic**: 9 components, USB connector `J1` (VBUS/GND/D-/D+), MCU with D-/D+ pins, 0 ERC errors.
- **Board**: 8 components, 7 nets, USB connector profile `usb` (9×7.5×3.4 mm nominal), 0 DRC errors.
- **Enclosure**: open-top shell with a front USB opening (about 11×4 mm with 1 mm margin) that fits the envelope.
- **Firmware**: 6 files including `include/hermod_usb_descriptor.h`; pins 1 `+3V3`, 2 `GND`, 3 `SDA`, 4 `SCL`, 5 `USB_DM`, 6 `USB_DP`.

### Descriptor header contents

- CDC (`usb.class = "cdc"`): `HERMOD_USB_DESCRIPTOR_KIND "cdc"`, `HERMOD_USB_CDC_BAUD 115200u`, 8N1 macros and `hermod_usb_cdc_config_t HERMOD_USB_CDC`.
- HID (`usb.class = "hid"`): a 33-byte vendor-defined report descriptor for 64-byte input/output reports (`HERMOD_HID_REPORT_DESCRIPTOR[]`), `HERMOD_HID_REPORT_BYTES 64u` and the length macro.

Native and Arduino templates print a descriptor summary, for example:

```text
usb_descriptor kind=cdc baud=115200 data_bits=8 parity=0 stop_bits=1
usb_descriptor kind=hid report_bytes=64 descriptor_length=33
```

## Frame output and local acceptance

Each sensor tick prints one stable `hermod-frame@1` line:

```text
HERMOD_FRAME v1 seq=0 usb=cdc product="USB Temperature Sensor" samples=temperature=24.00
```

Build the native project, capture the program output and run acceptance:

```bash
node node_modules/dsh-hermod/scripts/acceptance.mjs   --project <firmware project> --output <captured stdout>
```

Expected: `FIRMWARE_FRAME_PROTOCOL` and `FIRMWARE_FRAMES_VALID` PASS; `frames` reports the protocol, frame count, USB class/product and sample keys.

## Notes and limits

- The descriptor header is a skeleton: it defines the line-coding config or report descriptor bytes and metadata for your USB stack, but does not implement a full TinyUSB/ESP-IDF stack or enumeration.
- HID reports are a generic vendor-defined 64-byte input/output format, not a standardized sensor usage page.
- No flashing or on-device debugging is exposed by default.
