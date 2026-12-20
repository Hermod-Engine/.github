# 10 分钟快速上手：从需求到可验证设计

[English](quickstart-10-minutes.md) · [中文](quickstart-10-minutes.zh.md) · [Français](quickstart-10-minutes.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

本演练根据一段书面需求构建 USB 温度传感器，生成真实原理图、PCB、STEP、外壳与固件产物，并依次走完六个检查点推进到 `Proposed`。全程在本机运行，不上传文件。

> 预发布提示：请使用 `dsh-hermod@0.2.0` 或更新的本地构建。若尚未安装工作区，请先阅读[本机安装](../onboarding-local.zh.md)。

## 你需要什么

- 已加载 Hermod Bundle 的 DSH profile，且 `doctor` 为 READY（见[本机安装](../onboarding-local.zh.md)）。
- KiCad 10.0.8；CadQuery 2.8（可选，用于探索）；PlatformIO 6.x 用于 native 构建。
- 仅需文本编辑器来复制下方需求。

## 第 1 步 — 新建画布并粘贴需求

打开 DSH，在左侧栏选择 **Hermod**，新建画布并打开产品节点。把以下需求 JSON 粘贴到需求/契约编辑器：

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

Hermod 会把它编译为设计规格：电源输入、3.3 V 稳压、一个 MCU、温度传感器、USB 数据接口、外壳与安装。不支持的能力会列为明确缺口，而不是猜测。

## 第 2 步 — 生成设计产物

打开产品 Inspector 的**设计生成**标签，先阅读设计规格，再按顺序生成并检查结果：

1. **原理图** — 真实 KiCad 文件，生成时即运行 ERC；预期 0 个 ERC error。
2. **PCB** — 包络感知网格布局并运行真实 DRC；预期 0 DRC error、0 未连接项。
3. **STEP** — 从 PCB 导出板级 STEP。
4. **外壳** — CadQuery 围绕板 STEP 生成开放顶外壳并切出 USB 连接器开孔；必须适配 100×80×25 mm 包络。
5. **固件** — 含引脚契约、USB CDC 描述符头文件与 I²C 设备表的 PlatformIO 工程。

每次生成都会写入契约路径、把画布打回 `Draft` 并记录 revision 历史。失败时不改 revision，并返回结构化错误码。

## 第 3 步 — 走完六个检查点

在工作区或产品 Inspector 中按顺序运行门禁：

| 阶段 | 验证内容 |
| --- | --- |
| 提案 | 需求与设计树完整 |
| 选型 | 主选型与 BOM 已就绪 |
| 电子 | 真实 ERC 与 DRC 在生成文件上通过 |
| 机械 | 板件在生成的外壳腔体内（真实 B-rep 容纳） |
| 跨域 | 端口方向、电压、协议与功率预算一致 |
| 调试 | 固件清单、引脚契约对照原理图网表与 native 构建通过 |

门禁通过返回结构化证据并推进画布；失败则保持 `Draft` 并生成风险热点或决策卡。修复原因后重新运行。

## 第 4 步 — 在本机验证

从安装好的 Bundle 运行确定性检查：

```bash
node node_modules/dsh-hermod/scripts/doctor.mjs
node node_modules/dsh-hermod/scripts/acceptance.mjs --project <固件工程目录>
```

如需验证 native 帧输出，捕获构建程序的标准输出并用 `--output` 传入：

```bash
<pio 构建产物> > /tmp/hermod-stdout.txt
node node_modules/dsh-hermod/scripts/acceptance.mjs --project <固件工程目录> --output /tmp/hermod-stdout.txt
```

验收脚本会校验清单、可选构建/引脚报告、`hermod-frame@1` 协议以及捕获的帧（`seq`、`usb`、`product`、采样键）。

## 第 5 步 — 保存与继续

- 如需反馈问题，从画布顶部导出诊断包。
- 升级前备份本地数据：`node node_modules/dsh-hermod/scripts/backup-profile.mjs --out <空目录>`。
- 继续阅读 [USB 传感器指南](usb-sensor-device.zh.md)、[环境监测节点指南](environment-sensor-node.zh.md)或[制造交付指南](manufacturing-handoff.zh.md)。

若某一步被阻断，请查看[故障排查](../troubleshooting.zh.md)与[错误码目录](../errors.zh.md)。
