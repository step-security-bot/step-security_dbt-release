[![StepSecurity Maintained Action](https://raw.githubusercontent.com/step-security/maintained-actions-assets/main/assets/maintained-action-banner.png)](https://docs.stepsecurity.io/actions/stepsecurity-maintained-actions)

# Github package 'latest' tag wrangler for containers

## Usage

Determines which tags a newly built container image should get at the package level. For example, whether `dbt-redshift:1.8.1` should also be tagged `dbt-redshift:1.8.latest` and `dbt-redshift:latest`.

Pre-releases only get their pinned version tag.

## Inputs
| Input | Description | Required |
| - | - | - |
| `package_name` | Package being published (i.e. `dbt-core`, `dbt-redshift`, etc.) | Yes |
| `new_version` | SemVer of the package being published (i.e. `1.7.2`, `1.8.0a1`, etc.) | Yes |
| `github_token` | Auth token for GitHub (must have `read:packages` scope) | Yes |

## Outputs
| Output | Description |
| - | - |
| `fully_qualified_tags` | Comma-separated list of fully qualified image tags to publish, e.g. `ghcr.io/dbt-labs/dbt-redshift:1.8.1,ghcr.io/dbt-labs/dbt-redshift:1.8.latest,ghcr.io/dbt-labs/dbt-redshift:latest` |

## Example workflow
```yaml
name: Ship it!
on:
  workflow_dispatch:
    inputs:
      package:
        description: The package to publish
        required: true
      version_number:
        description: The version number
        required: true

jobs:
  tags:
    runs-on: ubuntu-latest
    steps:
    - name: Get the tags to publish
      id: tags
      uses: step-security/dbt-release/latest-wrangler@v1
      with:
        package_name: ${{ github.event.inputs.package }}
        new_version: ${{ github.event.inputs.version_number }}
        github_token: ${{ secrets.GITHUB_TOKEN }}
    - name: Print the results
      run: |
        echo "Tags: ${{ steps.tags.outputs.fully_qualified_tags }}"
```
