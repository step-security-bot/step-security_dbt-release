import json
import os
import re

import requests
from semantic_version import Version
from typing import List


def increment_latest_version(released_versions: List[str], target_version: str) -> Version:
    """Retrieve the latest version matching the major.minor and release stage
       semantic version if it exists. Ignores the patch version.

    Args:
        released_versions (List[str]): List of semantic versions (1.0.0.0rc, 2.3.5) to match against
        target_version (str): semantic version (1.0.0.0rc, 2.3.5) to match against

    Returns:
        Version: The latest version.
    """
    target_version = Version.coerce(target_version)
    latest_version = target_version
    latest_version.prerelease = ("post0",)

    # Function to extract the numeric part from prerelease tags, even malformed ones
    # like 'post01' or 'post2' if they end up in the archive
    def get_post_number(version: Version) -> int:
        prerelease = version.prerelease[0]
        match = re.match(r'(\D*)(\d+)', prerelease)  # Capture any non-digit prefix and the numeric part
        return int(match.group(2)) if match else 0

    for version in released_versions:
        version = Version.coerce(version)

        # semantic_version does not handle build metadata, so we need to move it to the prerelease field
        if not version.prerelease and version.build:
            version.prerelease = version.build
            version.build = []
        if (
                version.major == latest_version.major
                and version.minor == latest_version.minor
                and version.patch == latest_version.patch
                and get_post_number(version) > get_post_number(latest_version)
        ):
            latest_version = version

    next_pre = re.sub(r"\d+", lambda x: str(int(x.group()) + 1), latest_version.prerelease[0])
    latest_version.prerelease = (next_pre,)
    latest_version.build = []

    return latest_version


def validate_subscription() -> None:
    event_path = os.environ.get("GITHUB_EVENT_PATH", "")
    repo_private: bool | None = None

    if event_path:
        try:
            with open(event_path) as f:
                event_data = json.load(f)
            repo_private = event_data.get("repository", {}).get("private")
        except Exception:
            pass

    upstream = "dbt-labs/dbt-release"
    action_repo = os.environ.get("GITHUB_ACTION_REPOSITORY", "")
    docs_url = "https://docs.stepsecurity.io/actions/stepsecurity-maintained-actions"

    print("")
    print("\u001b[1;36mStepSecurity Maintained Action\u001b[0m")
    print(f"Secure drop-in replacement for {upstream}")
    if repo_private is False:
        print("\u001b[32m\u2713 Free for public repositories\u001b[0m")
    print(f"\u001b[36mLearn more:\u001b[0m {docs_url}")
    print("")

    if repo_private is False:
        return

    server_url = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
    body: dict[str, str] = {"action": action_repo}
    if server_url != "https://github.com":
        body["ghes_server"] = server_url

    github_repository = os.environ.get("GITHUB_REPOSITORY", "")
    api_url = (
        "https://agent.api.stepsecurity.io/v1/github/"
        f"{github_repository}/actions/maintained-actions-subscription"
    )

    try:
        response = requests.post(api_url, json=body, timeout=3)
        if response.status_code == 403:
            print(
                "::error::\u001b[1;31mThis action requires a StepSecurity subscription for private repositories.\u001b[0m"
            )
            print(
                f"::error::\u001b[31mLearn how to enable a subscription: {docs_url}\u001b[0m"
            )
            raise SystemExit(1)
    except SystemExit:
        raise
    except Exception:
        print("Timeout or API not reachable. Continuing to next step.")

def main():
    validate_subscription()

    versions_published = os.environ.get("INPUT_VERSIONS_PUBLISHED", "")
    released_versions = list(filter(None, versions_published.split(",")))
    target_version = os.environ["INPUT_VERSION_NUMBER"]
    latest_version = increment_latest_version(released_versions, target_version)
    internal_release_version = f"{latest_version.major}.{latest_version.minor}.{latest_version.patch}{latest_version.prerelease[0]}"

    print(f"[Debug] internal_release_version: {internal_release_version}")
    github_output = os.environ.get("GITHUB_OUTPUT")
    with open(github_output, "at", encoding="utf-8") as gh_output:
        gh_output.write(f"internal_release_version={internal_release_version}\n")


if __name__ == "__main__":
    main()
