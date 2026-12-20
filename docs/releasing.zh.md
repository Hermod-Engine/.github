# Hermod 发布手册

[English](releasing.md) · [中文](releasing.zh.md) · [Français](releasing.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> 预发布：Hermod 0.2.0 为当前发布版本（八个包均为 0.2.0，更新记录日期 2026-12-20），按依赖顺序推送 `v0.2.0` tag 即可发布。

Hermod 通过 GitHub Actions 与 npm **Trusted Publishing（OIDC）** 发布八个包。仓库与组织 secrets 中不保存 `NPM_TOKEN`、`NODE_AUTH_TOKEN` 或长期 bypass-2FA token。

## 一次性 npm 配置

这些包已在 npm 上存在（0.1.0，2026-12-14 发布），因此每个包都可以注册 trusted publisher。对下表每个包：登录 npmjs.com（需要交互式 2FA），打开包页面 → **Settings → Trusted publishing**，选择 **GitHub Actions**，填写：

| 字段 | 值 |
|---|---|
| Publisher | GitHub Actions |
| Organization or user | `Hermod-Engine` |
| Repository | 下表对应仓库名 |
| Workflow filename | `release.yml` |
| Environment name | 留空 |

| 包 | 仓库 |
|---|---|
| `dsh-hermod-thor` | `Hermod-Engine/dsh-hermod-thor` |
| `dsh-hermod-magni` | `Hermod-Engine/dsh-hermod-magni` |
| `dsh-hermod-mimir` | `Hermod-Engine/dsh-hermod-mimir` |
| `dsh-hermod-kvasir` | `Hermod-Engine/dsh-hermod-kvasir` |
| `dsh-hermod-brokkr` | `Hermod-Engine/dsh-hermod-brokkr` |
| `dsh-hermod-canvas` | `Hermod-Engine/dsh-hermod-canvas` |
| `dsh-hermod-heimdall` | `Hermod-Engine/dsh-hermod-heimdall` |
| `dsh-hermod` | `Hermod-Engine/dsh-hermod` |

Workflow filename 必须包含 `.yml` 且与 `.github/workflows/` 下的文件完全一致（`release.yml`）。重命名工作流后，需要在 npmjs 上逐个更新所有包的 trusted publisher 配置。

## 发布流程

1. 更新待发布包 `package.json` 中的 `version`。次版本或主版本发布时同步更新 `dsh-hermod` 的依赖范围；协调发布保持八个包版本一致。
2. 提交并推送到 `main`，等待三平台 CI 矩阵通过。
3. 创建并推送 `v<version>` 形式的 tag：

   ```sh
   git tag v0.2.0
   git push origin v0.2.0
   ```

   按依赖顺序推送 tag：`thor → magni → mimir → kvasir → brokkr → canvas → heimdall → dsh-hermod`。打 tag 前请更新[更新记录](changelog.zh.md)的 `Unreleased` 部分，发布时把条目移入新版本。
4. **Release** 工作流校验 tag 与 `package.json` 一致，运行测试与构建，然后执行 `npm publish --access public`。npm 用 GitHub OIDC token 换取短期发布凭证，并自动附加 provenance。
5. 用 `npm view <package>@<version> version` 核对；安装后可用 `npm audit signatures` 检查 registry 签名与 attestation，包页面也会显示 provenance。

## 试运行与手动发布

打开 **Actions → Release → Run workflow**：`publish` 保持默认 `false` 时跳过 tag 校验，只运行测试与构建，不发布；设为 `true` 会发布当前 `package.json` 版本（仅适用于尚未登录 npm 的版本）。推送 `v*` tag 始终会发布。

## 约束

- Trusted Publishing 仅支持 GitHub 托管 runner 与公开源仓库；每个 `package.json` 的 `repository.url` 必须与运行工作流的 GitHub 仓库一致。
- 工作流保留 `permissions: id-token: write`，固定 npm ≥ 11.5.1（当前 11.7.0），且不设置 `registry-url` 或任何 npm token；`setup-node` 写入的空 `_authToken` 会掩盖 OIDC 交换。
- 已发布版本不可覆盖；发布有误时发布新的补丁版本，必要时执行 `npm deprecate <package>@<version>`。
- 发布准备（2026-12-20）：各 `package.json` 版本与 `dsh-hermod` 依赖范围已升至 `0.2.0` / `^0.2.0`，更新记录已切到 `[0.2.0] - 2026-12-20`。提交后请运行测试与 `scripts/validate-bundle.mjs`，再按依赖顺序推送八个 `v0.2.0` tag。npm 上出现 0.2.0 后，将安装文档中的 `0.1.0` 更新为 `0.2.0` 并刷新状态页验证日期。
- 当前状态（2026-12-14）：八个仓库均已包含 `release.yml`，组织模板也已更新；八个包的 Trusted Publisher 均已在 npmjs 注册。验证：`dsh-hermod-thor` 的 `publish=false` 试运行通过；八个仓库的 `publish=true` 均完成测试与构建并通过 OIDC 交换，仅因 0.1.0 已发布而停在预期的版本冲突。仓库与组织密钥中均不保存任何 npm token。
