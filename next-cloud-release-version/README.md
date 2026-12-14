[![StepSecurity Maintained Action](https://raw.githubusercontent.com/step-security/maintained-actions-assets/main/assets/maintained-action-banner.png)](https://docs.stepsecurity.io/actions/stepsecurity-maintained-actions)

# Get Next Cloud Release Version

Determines the release semver for the next release to dbt Cloud.

## Inputs
| Input | Description |
| - | - |
| `version_number` | SemVer of the package being published (i.e. `1.7.2`, `1.8.0a1`, etc.) |
| `versions_published` | Comma delimited list of versions that have been published |

## Outputs
| Output | Description |
| - | - |
| `internal_release_version` | The internal release version to use for the next release |

## Example workflow
```yaml
jobs:
  release:
    runs-on: ubuntu-latest
    steps:
    - name: Get next cloud release version
      id: next_version
      uses: step-security/dbt-release/next-cloud-release-version@v1
      with:
        version_number: 1.8.0
        versions_published: 1.7.0,1.7.1
    - name: Print the result
      run: echo "${{ steps.next_version.outputs.internal_release_version }}"
```
