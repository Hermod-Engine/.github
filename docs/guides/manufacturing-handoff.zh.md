# 指南：制造包、DFM 与本地交付清单

[English](manufacturing-handoff.md) · [中文](manufacturing-handoff.zh.md) · [Français](manufacturing-handoff.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

本指南覆盖从已生成 PCB 到制造包、DFM 检查、本地-only 交付清单以及模拟板厂流程的完整路径。整个过程不上传文件、不产生真实订单。

## 前置条件

- 已生成且通过 DRC 的板文件（`boardPath`）。
- 已挂载 Thor，用于 Gerber/钻孔/坐标导出与 DFM。
- 契约可选填 `manufacturingPanel` 与 `manufacturingImpedance`。请只填入板厂的真实规则；缺省时 DFM 会把对应检查标为未检查。

## 第 1 步 — 生成并检查制造包

在 Inspector 的制造包标签点击生成，或调用 `manufacturing.generate` 端点。Hermod 使用 `kicad-cli` 导出 Gerber、Excellon 钻孔与坐标 CSV，归一化后运行 DFM：

- 板框存在与闭合（0.02 mm 容差）；
- 可选拼板：行列、片数、利用率与工艺边；
- 可选 IPC-2141 微带阻抗（按声明的叠层/规则）。

生成写入 `contract.manufacturing` 并把画布打回 `Draft`。就绪检查用 `statSync` 核对包内每个文件、板框、钻孔与坐标行数，并把 BOM 缺口或最近 DRC 失败记为 warning。缺少源或执行器时返回结构化错误码（`CANVAS_MANUFACTURING_SOURCE_MISSING`、`CANVAS_MANUFACTURING_UNAVAILABLE`），不改 revision。

## 第 2 步 — 生成本地交付清单

就绪为 READY 后点击**生成交付清单**或调用 `manufacturing.handoff`。Hermod 对板文件、Gerber、钻孔与坐标文件计算 SHA-256，并写入 `contract.manufacturingHandoff`（`transport: "local"`，数量默认 5）。**全程不发起网络请求、不上传、不下真实订单。** 未就绪时返回 `CANVAS_MANUFACTURING_NOT_READY`。

## 第 3 步 — 模拟板厂报价与下单

制造包 Inspector 提供模拟板厂区块：

1. 选择场景（`normal`、`express`、`economy`）、数量与可选层数。
2. 获取报价——价格与交期由板框、层数、数量确定性派生，写入 `contract.manufacturingQuote`。
3. 模拟下单——要求就绪制造包、已保存报价与交付清单；包指纹是交付清单文件哈希的组合散列，回执标记为 `simulated`（`SIM-…`）。

整个流程确定性且离线。真实板厂适配器只需在配置凭证与显式授权后实现同一接口。

## 限制

- 钻孔与坐标导出基于生成板；量产前请在板厂查看器中复核。
- DFM 是聚焦预检（板框、拼板、阻抗），不是完整板厂规则库。
- 交付清单仅本地；向制造商传输文件有意不包含在范围内。

制造与 DFM 错误码见[错误码与处理](../errors.zh.md)，模拟边界见[状态与边界](../status.zh.md)。
