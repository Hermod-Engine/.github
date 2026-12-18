# 指南：USB 传感器设备

[English](usb-sensor-device.md) · [中文](usb-sensor-device.zh.md) · [Français](usb-sensor-device.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

本指南构建一个 USB 传感器加密狗：USB Type-C 数据接口、MCU、I²C 温度传感器、USB CDC 或 HID 描述符头文件、native 固件帧，以及带前侧 USB 开孔的外壳。

## 需求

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

100×80×25 mm 包络可容纳 8 元件板；80×50×20 mm 过小，会返回 `BOARD_ENVELOPE_TOO_SMALL`。

### CDC 还是 HID？

- USB 数据接口由非供电措辞（名称、用途、接口）识别；纯 `USB 5 V` 供电不会生成 USB 数据接口。
- 默认 class 为 `cdc`（虚拟串口传感帧）。
- 出现 `hid`、`human interface`、`keyboard`、`mouse`、`键盘`、`鼠标`等词时选择 `hid`。
- 产品名取需求名称（未命名回退 `Hermod USB Sensor`）。

## 生成产物

- **原理图**：9 个元件，USB 连接器 `J1`（VBUS/GND/D-/D+），MCU 带 D-/D+ 引脚，ERC 0 error。
- **PCB**：8 个元件、7 个网络，USB 连接器轮廓 `usb`（标称 9×7.5×3.4 mm），DRC 0 error。
- **外壳**：开放顶外壳带前侧 USB 开孔（含 1 mm 余量约 11×4 mm），适配包络。
- **固件**：6 个文件，含 `include/hermod_usb_descriptor.h`；引脚 1 `+3V3`、2 `GND`、3 `SDA`、4 `SCL`、5 `USB_DM`、6 `USB_DP`。

### 描述符头文件内容

- CDC（`usb.class = "cdc"`）：`HERMOD_USB_DESCRIPTOR_KIND "cdc"`、`HERMOD_USB_CDC_BAUD 115200u`、8N1 宏与 `hermod_usb_cdc_config_t HERMOD_USB_CDC`。
- HID（`usb.class = "hid"`）：33 字节 vendor-defined 报告描述符（64 字节输入/输出报告，`HERMOD_HID_REPORT_DESCRIPTOR[]`）、`HERMOD_HID_REPORT_BYTES 64u` 与长度宏。

native 与 Arduino 模板会打印描述符摘要，例如：

```text
usb_descriptor kind=cdc baud=115200 data_bits=8 parity=0 stop_bits=1
usb_descriptor kind=hid report_bytes=64 descriptor_length=33
```

## 帧输出与本机验收

每个传感 tick 输出一行稳定的 `hermod-frame@1`：

```text
HERMOD_FRAME v1 seq=0 usb=cdc product="USB Temperature Sensor" samples=temperature=24.00
```

构建 native 工程，捕获程序输出并运行验收：

```bash
node node_modules/dsh-hermod/scripts/acceptance.mjs   --project <固件工程> --output <捕获的标准输出>
```

预期：`FIRMWARE_FRAME_PROTOCOL` 与 `FIRMWARE_FRAMES_VALID` 为 PASS；`frames` 返回协议、帧数、USB class/product 与采样键。

## 说明与限制

- 描述符头文件是骨架：它定义 line coding 配置或报告描述符字节与元数据，供你的 USB 栈使用，但不实现完整 TinyUSB/ESP-IDF 协议栈或枚举。
- HID 报告是通用 vendor-defined 64 字节输入/输出格式，不是标准化传感器 usage page。
- 默认不暴露烧录与在板调试。
