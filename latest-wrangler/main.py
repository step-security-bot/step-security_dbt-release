import json
import os
import sys
from typing import List, Optional

from packaging.version import Version, parse
import requests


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
    package_name: str = os.environ["INPUT_PACKAGE_NAME"]
    new_version: Version = parse(os.environ["INPUT_NEW_VERSION"])
    github_token: str = os.environ["INPUT_GITHUB_TOKEN"]

    response = _package_metadata(package_name, github_token)
    _validate_response(response)
    published_versions = _published_versions(response)
    new_version_tags = _new_version_tags(new_version, published_versions)
    _register_tags(new_version_tags, package_name)


def _package_metadata(package_name: str, github_token: str) -> requests.Response:
    url = f"https://api.github.com/orgs/dbt-labs/packages/container/{package_name}/versions"
    return requests.get(url, auth=("", github_token))


def _published_versions(response: requests.Response) -> List[Optional[Version]]:
    package_metadata = response.json()
    return [
        parse(tag)
        for version in package_metadata
        for tag in version["metadata"]["container"]["tags"]
        if "latest" not in tag
    ]


def _new_version_tags(new_version: Version, published_versions: List[Optional[Version]]) -> List[str]:
    latest = "latest"
    latest_minor = f"{new_version.major}.{new_version.minor}.latest"
    pinned = str(new_version)

    published_patches = [
        patch
        for patch in published_versions
        if patch.major == new_version.major and patch.minor == new_version.minor
    ]

    # pre-releases don't get tagged with `latest` tags
    if new_version.is_prerelease:
        tags = [pinned]

    # first releases are automatically the latest
    elif not published_versions:
        tags = [pinned, latest_minor, latest]

    # the overall latest release is also the latest minor release
    elif new_version > max(published_versions):
        tags = [pinned, latest_minor, latest]

    # first minor releases are automatically the latest minor release
    elif not published_patches:
        tags = [pinned, latest_minor]

    # this is a patch release that was released chronologically
    elif new_version > max(published_patches):
        tags = [pinned, latest_minor]

    # this is a patch release that was released off-cycle
    else:
        tags = [pinned]

    return tags


def _register_tags(tags: List[str], package_name: str) -> None:
    fully_qualified_tags = ",".join([f"ghcr.io/dbt-labs/{package_name}:{tag}" for tag in tags])
    github_output = os.environ.get("GITHUB_OUTPUT")
    with open(github_output, "at", encoding="utf-8") as gh_output:
        gh_output.write(f"fully_qualified_tags={fully_qualified_tags}\n")


def _validate_response(response: requests.Response) -> None:
    if response.status_code != 200:
        try:
            message = response.json().get("message", response.text)
        except ValueError:
            message = response.text
        print(f"::error::Call to GitHub API failed: {response.status_code} - {message}")
        sys.exit(1)


if __name__ == "__main__":
    main()
