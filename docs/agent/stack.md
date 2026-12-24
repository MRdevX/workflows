# Stack

Read the official docs for the pinned version before using an API. Dependabot bumps the actions
monthly; the file named here is always the current pin.

## Tools

| Tool | Version | Pinned in | Docs |
| ---- | ------- | --------- | ---- |
| Node.js | 26 | `.nvmrc`, `.node-version` | <https://nodejs.org/docs/latest-v26.x/api/> |
| pnpm | 12.30.1 | `package.json` (`packageManager`) | <https://pnpm.io> |
| Terraform (fixture only) | 1.17.3 | `test/fixture/.terraform-version` | <https://developer.hashicorp.com/terraform/docs> |
| cocogitto | 7.0.0 | `.github/workflows/version.yml`, `.github/workflows/ci.yml` | <https://docs.cocogitto.io> |
| actionlint | 1.7.12 | `.github/workflows/ci.yml` | <https://github.com/rhysd/actionlint/tree/v1.7.12/docs> |

## Actions

| Action | Version | Used in |
| ------ | ------- | ------- |
| [`actions/checkout`](https://github.com/actions/checkout) | v7.0.1 | workflows |
| [`actions/setup-node`](https://github.com/actions/setup-node) | v7.2.0 | `actions/setup-node/action.yml`, `check.yml`, `capo-sync.yml` |
| [`actions/cache`](https://github.com/actions/cache) | v6.1.0 | `actions/setup-node/action.yml`, `actions/setup-terraform/action.yml` |
| [`actions/create-github-app-token`](https://github.com/actions/create-github-app-token) | v3.5.0 | `capo-sync.yml` |
| [`pnpm/action-setup`](https://github.com/pnpm/action-setup) | v6.1.1 | `actions/setup-node/action.yml` |
| [`hashicorp/setup-terraform`](https://github.com/hashicorp/setup-terraform) | v4.0.1 | `actions/setup-terraform/action.yml` |
| [`zizmorcore/zizmor-action`](https://github.com/zizmorcore/zizmor-action) | v0.9.2 | `ci.yml` |

GitHub's reference:
[workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax),
[action metadata](https://docs.github.com/en/actions/reference/workflows-and-actions/metadata-syntax),
[reusable workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows).
