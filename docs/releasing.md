# Releasing Hermod Packages

[English](releasing.md) · [中文](releasing.zh.md) · [Français](releasing.fr.md) · [Docs portal](https://hermod-engine.github.io/.github/)

> Pre-release: Hermod 0.2.0 is the current release (all eight packages at 0.2.0, changelog dated 2026-12-20), published by pushing the `v0.2.0` tags in dependency order.

Hermod publishes its eight packages from GitHub Actions with npm **Trusted Publishing (OIDC)**. No `NPM_TOKEN`, `NODE_AUTH_TOKEN` or long-lived bypass-2FA token is stored in the repositories or organization secrets.

## One-time npm configuration

The packages already exist on npm (0.1.0, published 2026-12-14), so each package can register its trusted publisher. For every package below, sign in to npmjs.com (interactive 2FA is required), open the package → **Settings → Trusted publishing**, choose **GitHub Actions**, and enter:

| Field | Value |
|---|---|
| Publisher | GitHub Actions |
| Organization or user | `Hermod-Engine` |
| Repository | repository name from the table below |
| Workflow filename | `release.yml` |
| Environment name | leave empty |

| Package | Repository |
|---|---|
| `dsh-hermod-thor` | `Hermod-Engine/dsh-hermod-thor` |
| `dsh-hermod-magni` | `Hermod-Engine/dsh-hermod-magni` |
| `dsh-hermod-mimir` | `Hermod-Engine/dsh-hermod-mimir` |
| `dsh-hermod-kvasir` | `Hermod-Engine/dsh-hermod-kvasir` |
| `dsh-hermod-brokkr` | `Hermod-Engine/dsh-hermod-brokkr` |
| `dsh-hermod-canvas` | `Hermod-Engine/dsh-hermod-canvas` |
| `dsh-hermod-heimdall` | `Hermod-Engine/dsh-hermod-heimdall` |
| `dsh-hermod` | `Hermod-Engine/dsh-hermod` |

The workflow filename must include `.yml` and match the file under `.github/workflows/` exactly (`release.yml`). Renaming the workflow requires updating the trusted publisher configuration on npmjs for every package.

## Release procedure

1. Update `version` in `package.json` for the packages being released. For minor or major releases, update the `dsh-hermod` dependency ranges as well; coordinated releases keep all eight packages at the same version.
2. Commit and push to `main`, and wait for the three-platform CI matrix to pass.
3. Create and push a tag in the form `v<version>`:

   ```sh
   git tag v0.2.0
   git push origin v0.2.0
   ```

   Push tags in dependency order: `thor → magni → mimir → kvasir → brokkr → canvas → heimdall → dsh-hermod`. Keep the [changelog](changelog.md) `Unreleased` section up to date before tagging; move entries under the new version when publishing.
4. The **Release** workflow verifies that the tag matches `package.json`, runs tests and the build, then runs `npm publish --access public`. npm exchanges the GitHub OIDC token for a short-lived publish credential and attaches provenance automatically.
5. Verify with `npm view <package>@<version> version`; after installing, `npm audit signatures` checks the registry signatures and attestations. The package page also shows the provenance attestation.

## Dry run and manual publishing

Open **Actions → Release → Run workflow**. With `publish` left `false` (the default) the workflow skips tag verification, runs tests and the build, and publishes nothing. With `publish=true` it publishes the current `package.json` version; this only works for a version that is not on npm yet. Pushing a `v*` tag always publishes.

## Constraints

- Trusted Publishing requires GitHub-hosted runners and a public source repository. Each `package.json` `repository.url` must match the GitHub repository running the workflow.
- The workflow keeps `permissions: id-token: write`, pins npm ≥ 11.5.1 (currently 11.7.0), and never sets `registry-url` or npm tokens; an empty `_authToken` written by `setup-node` would mask the OIDC exchange.
- Published versions are immutable. Recover from a bad release by publishing a new patch version and running `npm deprecate <package>@<version>` if needed.
- Release preparation (2026-12-20): package.json versions and `dsh-hermod` dependency ranges are `0.2.0` / `^0.2.0`; the changelog is cut at `[0.2.0] - 2026-12-20`. Run tests and `scripts/validate-bundle.mjs` after committing, then push the eight `v0.2.0` tags in dependency order. After the registry shows 0.2.0, update install references from `0.1.0` to `0.2.0` and refresh the status verification date.
- Current status (2026-12-14): all eight repositories contain `release.yml` and the organization templates; the Trusted Publisher is registered on npmjs for all eight packages. Verification: a `publish=false` dry run passed on `dsh-hermod-thor`, and `publish=true` on all eight repositories completed tests and the build and passed the OIDC exchange, failing only with the expected version conflict because 0.1.0 is already published. No npm token is stored anywhere.
