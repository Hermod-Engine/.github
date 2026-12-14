#!/usr/bin/env node
/**
 * Verify that every Hermod package repository carries a tag-triggered,
 * token-free npm Trusted Publishing workflow.
 *
 * Usage: node scripts/check-release-workflows.mjs [--root <workspace>]
 */

import { readFileSync, existsSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const MIN_NPM = [11, 5, 1]
const REPOS = [
  'dsh-hermod-thor',
  'dsh-hermod-magni',
  'dsh-hermod-mimir',
  'dsh-hermod-kvasir',
  'dsh-hermod-brokkr',
  'dsh-hermod-canvas',
  'dsh-hermod-heimdall',
  'dsh-hermod',
]

function parseArgs(argv) {
  let root = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..')
  for (let i = 0; i < argv.length; i += 1) {
    if (argv[i] === '--root') root = resolve(argv[++i] ?? '')
    else throw new Error(`Unknown argument: ${argv[i]}`)
  }
  return { root }
}

function requireCheck(ok, message, errors) {
  if (!ok) errors.push(message)
}

function versionAtLeast(version, minimum) {
  const parts = version.split('.').map(Number)
  for (let i = 0; i < 3; i += 1) {
    if ((parts[i] ?? 0) > minimum[i]) return true
    if ((parts[i] ?? 0) < minimum[i]) return false
  }
  return true
}

const { root } = parseArgs(process.argv.slice(2))
const errors = []
for (const repo of REPOS) {
  const workflowPath = join(root, repo, '.github', 'workflows', 'release.yml')
  const manifestPath = join(root, repo, 'package.json')
  if (!existsSync(manifestPath)) {
    errors.push(`${repo}: missing package.json`)
    continue
  }
  const manifest = JSON.parse(readFileSync(manifestPath, 'utf8'))
  requireCheck(
    manifest.repository?.url === `git+https://github.com/Hermod-Engine/${repo}.git`,
    `${repo}: repository.url must match Hermod-Engine/${repo}`,
    errors,
  )
  if (!existsSync(workflowPath)) {
    errors.push(`${repo}: missing .github/workflows/release.yml`)
    continue
  }
  const text = readFileSync(workflowPath, 'utf8')
  requireCheck(/^\s*id-token:\s*write\s*$/m.test(text), `${repo}: release workflow needs id-token: write`, errors)
  requireCheck(/tags:\s*\n\s*-\s*['"]?v\*['"]?/.test(text), `${repo}: release workflow must trigger on v* tags`, errors)
  requireCheck(text.includes('npm publish --access public'), `${repo}: release workflow must publish with --access public`, errors)
  requireCheck(!/registry-url\s*:/.test(text), `${repo}: release workflow must not set registry-url`, errors)
  requireCheck(!/NODE_AUTH_TOKEN|NPM_TOKEN/.test(text), `${repo}: release workflow must not reference npm tokens`, errors)
  const npmPin = text.match(/npm@(\d+\.\d+\.\d+)/)
  requireCheck(
    npmPin !== null && versionAtLeast(npmPin[1], MIN_NPM),
    `${repo}: release workflow must pin npm >= ${MIN_NPM.join('.')}`,
    errors,
  )
}

if (errors.length > 0) {
  console.error('Release workflow check failed:')
  for (const error of errors) console.error(`- ${error}`)
  process.exit(1)
}
console.log(`OK: ${REPOS.length} release workflows use tag-triggered npm Trusted Publishing`)
