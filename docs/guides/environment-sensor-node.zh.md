# 指南：环境传感节点

[English](environment-sensor-node.md) · [中文](environment-sensor-node.zh.md) · [Français](environment-sensor-node.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

本指南构建一个室内环境节点：USB Type-C 供电、I²C 温湿度/气压/IMU 感知、带通风槽的外壳和 native 固件，对应 M35 与 M36 新增的生成能力。

## 需求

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

此元件数量建议包络不小于 120×80×30 mm；生成器为 11 个元件使用确定性 6×2 网格，若包络过小会返回 `BOARD_ENVELOPE_TOO_SMALL` 及所需尺寸。

## 设计规格包含什么

- 功能块：`power-input`、`power-regulation`、`mcu`、`sensor-temperature`、`sensor-humidity`、`sensor-pressure`、`sensor-imu`、`usb`、`enclosure`、`mounting`、`firmware`。
- 接口：`usb`（连接器 + MCU D-/D+）、`i2c`（MCU + 四个传感器）、`mechanical`。
- 固件引脚：1 `+3V3`、2 `GND`、3 `SDA`、4 `SCL`、5 `USB_DM`、6 `USB_DP`。
- I²C 设备表：temperature `0x48`、humidity `0x40`、pressure `0x76`、imu `0x68`。
- USB 描述符骨架：`cdc`（传感数据默认），产品名来自需求名称。
- 外壳通风：`left`、`right`、`back` 三面各 5 条槽（标称 2×8 mm，按墙高裁剪）。

## 生成与检查

按[快速上手](quickstart-10-minutes.zh.md)在产品 Inspector 依次生成原理图、PCB、STEP、外壳与固件。当前工具链的真实结果：

- **原理图**：12 个元件，USB 连接器 `J1` 的 D-/D+ 接到 MCU，ERC 0 error（库 warning 仅作证据）。
- **PCB**：11 个元件、7 个网络、包络感知网格布局、USB 连接器位于前边，DRC 0 error、0 未连接。
- **STEP**：从板生成 STEP 时自动导出。
- **外壳**：开放顶外壳含前侧 USB 开孔与 15 条通风槽；生成腔体通过真实 B-rep 容纳检查。
- **固件**：含 `include/hermod_board.h`、`include/hermod_usb_descriptor.h`（CDC 115200 8N1）的 6 文件 PlatformIO 工程。native 构建每个 tick 输出一帧：

```text
HERMOD_FRAME v1 seq=0 usb=cdc product="Environment Node" samples=temperature=24.00;humidity=48.00;pressure=1013.20;imu=0.00
```

## 在本机验证固件

```bash
node node_modules/dsh-hermod/scripts/acceptance.mjs --project <固件工程> --output <捕获的标准输出>
```

验收脚本会检查清单、源码/头文件的 `hermod-frame@1` 声明以及捕获帧（序号、USB class/product、temperature/humidity/pressure/imu 采样键；display 不包含在采样中）。

## 说明与限制

- I²C 地址与通风槽是写入 `assumptions` 的确定性脚手架默认值，请与所选器件和外壳需求核对。
- native 模板中的传感器采样是确定性演示值，不是真实 I²C 读取；可把驱动接入生成的设备表而不改变协议格式。
- 外壳支持连接器开孔与通风槽；螺纹嵌件、螺钉等其他安装特征尚未生成。
