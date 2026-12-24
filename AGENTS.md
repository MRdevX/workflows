# workflows: agent guide

Shared GitHub Actions for pnpm and Node projects: composite actions in `actions/` and reusable
workflows in `.github/workflows/`. Other repositories call them pinned to a commit SHA.
[`README.md`](README.md) is the user documentation.

## House rules

Every change follows the house rules. Full text, shared across all projects:

@.agents/house-rules.md

The rules, hooks and ticket loop are vendored from `github.com/MRdevX/capo`; its skills and agents
come from the `capo@capo` plugin. Never edit the copy: change the house-rules repo, then run
`node scripts/house-rules.mjs sync` and commit the result.

## Project facts

| Fact | Value |
| ---- | ----- |
| Gate | The `CI` workflow, `.github/workflows/ci.yml` (on the PR and on pushes to `main`); locally `actionlint` before pushing |
| Issue reference | `Fixes #123`, one per line, at the end of the Overview |
| Extra PR sections | none |
| Endpoint sources | none |
| Slice layout | One composite action per folder, `actions/<name>/action.yml`; one reusable workflow per file in `.github/workflows/` |
| Decision records | `docs/decisions/`, files named `NNNN-short-slug.md` |
| Stack doc | `docs/agent/stack.md` |
| Devices | none |
| Cleanup | none |
| Ticket loop | none |
| Tracker | `github` issues |
| Error tracker | none |
| Logs | none |
| Consumers | Any repository that calls these actions and workflows. The contract is the `inputs` and `outputs` of `actions/*/action.yml`, and the `workflow_call` inputs, secrets, outputs and required permissions of `check.yml`, `version.yml` and `capo-sync.yml` |
| Worktrees | `git worktree` |
| Security scan | none for semgrep; zizmor runs in the gate, configured in `.github/zizmor.yml` |

## Layout and commands

| Path | Is |
| ---- | -- |
| `actions/` | The composite actions |
| `.github/workflows/check.yml`, `version.yml`, `capo-sync.yml` | The reusable workflows |
| `.github/workflows/ci.yml` | The gate: lint, every action against the fixture, the version fallback |
| `.github/workflows/main.yml` | This repository's own caller of `version.yml` |
| `test/fixture/` | The pnpm workspace the gate runs the actions on |
| `test/version/` | The `version.yml` patch fallback test |

| Command | Does |
| ------- | ---- |
| `actionlint` | Lints the workflows. The gate first rewrites `$/` references to `./` in a copy, because actionlint 1.7 rejects `$/` |
| `python3 test/version/fallback.py` | Tests the patch fallback; needs `cog` on the `PATH`, at the version `ci.yml` pins |
| `node scripts/house-rules.mjs sync` | Updates the vendored house rules |

## Guardrails

- **The root workspace is a fixture, not this repository's own package.** `package.json`,
  `pnpm-lock.yaml`, `pnpm-workspace.yaml`, `turbo.json`, `.nvmrc`, `.node-version` and
  `packages/app/package.json` must be identical to their copies in `test/fixture/`, or Lint fails.
  Change both together, and add no repository scripts or dependencies to them.
- **`version` in `package.json` is fixture data.** The gate asserts `0.4.2`. This repository's
  version is its git tag.
- **`version.yml` owns versions.** Every merge to `main` commits a version, writes `CHANGELOG.md`,
  tags and drafts a release. Never edit the changelog or tag by hand. Publishing the draft is the
  release, and a person does it.
- **A reusable workflow refers to this repository's actions as `$/actions/<name>`.** `./` would
  resolve in the caller's checkout.
- **`version.yml` and `ci.yml` each pin cocogitto and its checksums.** Change both, or the test
  covers a version that does not ship.
- **Nothing here names a project, host, runner or secret.** Callers pass their own as inputs.
- **This repository is public, so its jobs stay on GitHub-hosted runners.** Pin third-party actions
  to a full commit SHA with the version as a comment.
