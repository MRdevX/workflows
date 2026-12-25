# workflows

Shared GitHub Actions for pnpm and Node projects: four composite actions and three reusable
workflows. Nothing here names a project, a host, a runner or a secret; a project passes its
own.

```
pull request ────▶ check.yml       one job, one command
merge to main ───▶ version.yml     one version commit and tag (cocogitto), one rolling draft release
publish draft ───▶ your release workflow, starting with actions/release-tag
```

## Use

Reference by commit SHA, with the version as a comment. Dependabot's `github-actions`
ecosystem keeps the pin current.

```yaml
- uses: MRdevX/workflows/actions/setup-node@<sha> # v0.1.2
  with:
    node-version-file: .nvmrc
```

A private repository under another owner can use this repo because it is public. An
organization that restricts actions to an allow-list adds `MRdevX/workflows/*`.

## Actions

Composite actions run inside your job: your runner, your checkout, your secrets.

| Action | Does | Inputs |
| ------ | ---- | ------ |
| [`setup-node`](actions/setup-node/action.yml) | pnpm from `packageManager`, Node from a version file, frozen install, `.turbo` cache unless `TURBO_TOKEN` is set | `node-version-file` (`.nvmrc`), `install-filter`, `ignore-scripts`, `turbo-cache-key` |
| [`setup-terraform`](actions/setup-terraform/action.yml) | Terraform at the pinned version, no wrapper, provider cache | `version-file` (`infra/.terraform-version`), `lock-file` |
| [`release-tag`](actions/release-tag/action.yml) | Tag to commit, semver, store version code and deploy base; refuses a tag that is off the default branch | `tag`, `version-file`, `default-branch`, `hint`, `token` |
| [`require-secrets`](actions/require-secrets/action.yml) | Fails in seconds, naming every empty secret | `required`, `service-accounts`, `hint` |

`release-tag` needs `fetch-depth: 0`. Its `base` output is the previous published release
with the same tag prefix, the ref an affected-only deploy diffs against.

## Reusable workflows

### `check.yml`

```yaml
jobs:
  check:
    uses: MRdevX/workflows/.github/workflows/check.yml@<sha> # v0.1.2
    with:
      command: pnpm gate
      node-version-file: .nvmrc
```

Inputs: `command` (required), `runner`, `node-version-file`, `install` (`setup-node` frozen
install, default true), `fetch-depth`, `timeout-minutes`. When `install` is true, the job
runs [`setup-node`](actions/setup-node/action.yml).

### `version.yml`

```yaml
on:
  push:
    branches: [main]

permissions:
  contents: read

jobs:
  version:
    uses: MRdevX/workflows/.github/workflows/version.yml@<sha> # v0.1.2
    permissions:
      contents: write
```

The caller needs a `cog.toml`. Each run makes one version commit for everything merged since
the last one (a patch when nothing was a `feat` or `fix`, so every merge can ship), pushes it
with its tags in one atomic push, deletes the previous draft and drafts a release on the new
repo-wide tag. Publish the draft to ship; trigger your release workflow on
`release: published`.

Inputs: `runner`, `before-bump` (a script, for example a tag repair), `release-name` (draft
title becomes `<name> X.Y.Z`), `app-client-id`. Outputs: `tag`, `version`, `sha`.

A default branch that requires status checks refuses the job token's push. Pass a GitHub App
that is a bypass actor of that rule: `app-client-id` and the `app-private-key` secret. The job
mints a token for the calling repository only, with contents write. Without an App, pass a
`token` secret that may push. The version commit carries `[skip ci]`, so its push starts no
workflow.

In `cog.toml`: `skip_ci = "[skip ci]"`, and for a monorepo
`generate_mono_repository_global_tag = true`.

### `capo-sync.yml`

```yaml
on:
  schedule:
    - cron: "0 6 * * 1"
  workflow_dispatch:

permissions:
  contents: read

jobs:
  capo:
    uses: MRdevX/workflows/.github/workflows/capo-sync.yml@<sha> # v0.4.0
    with:
      app-client-id: ${{ vars.CAPO_SYNC_APP_CLIENT_ID }}
    secrets:
      app-private-key: ${{ secrets.CAPO_SYNC_APP_PRIVATE_KEY }}
```

Runs the caller's capo sync (`node scripts/house-rules.mjs sync` by default) against capo's
latest `main` and keeps one pull request open from the `capo-sync` branch, retitled
`chore(agents): sync capo <sha>` on each run. Nothing changed, nothing opened.

A pull request opened with the job token runs no CI, so pass a GitHub App: `app-client-id`
and the `app-private-key` secret. The job mints a token for the calling repository only, with
contents and pull-requests write. Install the App on every owner whose repos call this. Or pass
a `token` secret with the same permissions. Inputs: `runner`, `command`, `branch`,
`app-client-id`.

## Choosing a runner

Each workflow takes `runner`: the `runs-on` value as JSON. GitHub has no fallback from a
self-hosted runner to a hosted one, so keep the choice in a repository variable and flip it
when the machine is away:

```yaml
with:
  runner: ${{ vars.CI_RUNNER || '"ubuntu-latest"' }}
```

```bash
gh variable set CI_RUNNER --body '["self-hosted","Linux"]'
```

```bash
gh variable delete CI_RUNNER
```

In your own jobs the same variable works as `runs-on: ${{ fromJSON(vars.CI_RUNNER || '"ubuntu-latest"') }}`.

Never point a public repository at a self-hosted runner: a pull request from a fork would run
its code on your machine.

## Working on this repo

`actionlint` before pushing. CI lints with actionlint and zizmor, runs every action
against [`test/fixture`](test/fixture), and checks that `version.yml` still patches a merge
with no `feat` or `fix`. Third-party actions are pinned to a full SHA at their
latest release. Commits are conventional; merging to `main` rolls the draft, and publishing
it is the release.
