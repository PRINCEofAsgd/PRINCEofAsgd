#!/usr/bin/env python3
"""Update supported statistics in a GitHub profile README table."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys
from typing import Optional, Set, Tuple
import urllib.error
import urllib.parse
import urllib.request


START_MARKER = "<!-- STATS:START -->"
END_MARKER = "<!-- STATS:END -->"
API_ROOT = "https://api.github.com"

# README column names are user-facing configuration. Every alias maps to one
# internal metric. Columns not listed here are deliberately left untouched.
FIELD_ALIASES = {
    "repositories": "repositories",
    "public repositories": "repositories",
    "repos": "repositories",
    "仓库": "repositories",
    "公开仓库": "repositories",
    "commits": "commits",
    "commit": "commits",
    "提交": "commits",
    "提交数": "commits",
    "pull requests": "pull_requests",
    "pull request": "pull_requests",
    "prs": "pull_requests",
    "pr": "pull_requests",
    "拉取请求": "pull_requests",
    "合并请求": "pull_requests",
    "stars received": "stars",
    "stars": "stars",
    "star": "stars",
    "获得的 star": "stars",
    "followers": "followers",
    "关注者": "followers",
    "following": "following",
    "正在关注": "following",
    "forks received": "forks",
    "forks": "forks",
    "fork": "forks",
    "issues": "issues",
    "issue": "issues",
    "议题": "issues",
    "gists": "gists",
    "public gists": "gists",
}

PROFILE_METRICS = {"repositories", "followers", "following", "gists"}
REPOSITORY_METRICS = {"stars", "forks"}


def api_get(path: str, token: Optional[str]) -> object:
    """Return decoded JSON from a GitHub REST API endpoint."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "github-profile-readme-updater",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = urllib.request.Request(f"{API_ROOT}{path}", headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API returned HTTP {error.code}: {details}") from error
    except urllib.error.URLError as error:
        raise RuntimeError(f"Could not reach the GitHub API: {error.reason}") from error


def normalize_field(field: str) -> str:
    """Normalize a Markdown table heading for alias matching."""
    normalized = re.sub(r"[`*_]", "", field.strip()).casefold()
    normalized = re.sub(r"^[^\w]+", "", normalized)
    return " ".join(normalized.split())


def metric_for_field(field: str) -> Optional[str]:
    """Return the metric represented by a heading, if it is supported."""
    return FIELD_ALIASES.get(normalize_field(field))


def parse_row(line: str) -> list[str]:
    """Parse a simple Markdown table row."""
    stripped = line.strip()
    if not stripped.startswith("|") or not stripped.endswith("|"):
        raise RuntimeError(f"Invalid Markdown table row: {line}")
    return [cell.strip() for cell in stripped[1:-1].split("|")]


def parse_table(block: str) -> Tuple[list[str], list[str], list[str]]:
    """Parse the header, alignment, and single value row inside the markers."""
    lines = [line for line in block.splitlines() if line.strip()]
    if len(lines) != 3:
        raise RuntimeError(
            "The statistics block must contain one header, one alignment row, "
            "and one value row"
        )

    headers, alignment, values = (parse_row(line) for line in lines)
    if not headers or len(headers) != len(alignment) or len(headers) != len(values):
        raise RuntimeError("All statistics table rows must contain the same columns")
    return headers, alignment, values


def get_search_count(query: str, endpoint: str, token: Optional[str]) -> int:
    """Return total_count from a GitHub search endpoint."""
    parameters = urllib.parse.urlencode({"q": query, "per_page": 1})
    response = api_get(f"/search/{endpoint}?{parameters}", token)
    if not isinstance(response, dict) or "total_count" not in response:
        raise RuntimeError(f"Unexpected response from the {endpoint} search API")
    return int(response["total_count"])


def get_owned_repository_totals(username: str, token: Optional[str]) -> dict[str, int]:
    """Return stars and forks received across owned public repositories."""
    safe_username = urllib.parse.quote(username, safe="")
    totals = {"stars": 0, "forks": 0}
    page = 1
    while True:
        repos = api_get(
            f"/users/{safe_username}/repos?type=owner&per_page=100&page={page}", token
        )
        if not isinstance(repos, list):
            raise RuntimeError("Unexpected response while fetching repositories")
        totals["stars"] += sum(int(repo.get("stargazers_count", 0)) for repo in repos)
        totals["forks"] += sum(int(repo.get("forks_count", 0)) for repo in repos)
        if len(repos) < 100:
            break
        page += 1
    return totals


def warn_failed(metrics: Set[str], error: Exception) -> None:
    """Report an API failure without preventing other metrics from updating."""
    names = ", ".join(sorted(metrics))
    print(f"warning: keeping previous value for {names}: {error}", file=sys.stderr)


def fetch_requested_stats(
    username: str, requested: Set[str], token: Optional[str]
) -> dict[str, int]:
    """Fetch only requested metrics, isolating failures by API operation."""
    stats: dict[str, int] = {}
    safe_username = urllib.parse.quote(username, safe="")

    requested_profile = requested & PROFILE_METRICS
    if requested_profile:
        try:
            profile = api_get(f"/users/{safe_username}", token)
            if not isinstance(profile, dict):
                raise RuntimeError("Unexpected response while fetching the profile")
            profile_values = {
                "repositories": int(profile.get("public_repos", 0)),
                "followers": int(profile.get("followers", 0)),
                "following": int(profile.get("following", 0)),
                "gists": int(profile.get("public_gists", 0)),
            }
            stats.update(
                {name: profile_values[name] for name in requested_profile}
            )
        except (RuntimeError, TypeError, ValueError) as error:
            warn_failed(requested_profile, error)

    requested_repositories = requested & REPOSITORY_METRICS
    if requested_repositories:
        try:
            totals = get_owned_repository_totals(username, token)
            stats.update(
                {name: totals[name] for name in requested_repositories}
            )
        except (RuntimeError, TypeError, ValueError) as error:
            warn_failed(requested_repositories, error)

    independent_metrics = {
        "commits": (f"author:{username}", "commits"),
        "pull_requests": (f"author:{username} type:pr", "issues"),
        "issues": (f"author:{username} type:issue", "issues"),
    }
    for metric, (query, endpoint) in independent_metrics.items():
        if metric not in requested:
            continue
        try:
            stats[metric] = get_search_count(query, endpoint, token)
        except (RuntimeError, TypeError, ValueError) as error:
            warn_failed({metric}, error)

    return stats


def render_table(
    headers: list[str], alignment: list[str], values: list[str]
) -> str:
    """Render a marker-wrapped Markdown statistics table."""
    rows = [headers, alignment, values]
    table = ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join([START_MARKER, *table, END_MARKER])


def update_readme(readme_path: Path, username: str, token: Optional[str]) -> bool:
    """Update recognized columns, or skip when statistics are not displayed."""
    content = readme_path.read_text(encoding="utf-8")
    start_count = content.count(START_MARKER)
    end_count = content.count(END_MARKER)
    if start_count == 0 and end_count == 0:
        print(f"{readme_path} has no statistics block; skipping.")
        return False
    if start_count != 1 or end_count != 1:
        raise RuntimeError("README must contain exactly one pair of statistics markers")

    before, remainder = content.split(START_MARKER, maxsplit=1)
    block, after = remainder.split(END_MARKER, maxsplit=1)
    headers, alignment, values = parse_table(block)

    field_metrics = [metric_for_field(header) for header in headers]
    requested = {metric for metric in field_metrics if metric is not None}
    unsupported = [
        header for header, metric in zip(headers, field_metrics) if metric is None
    ]
    if unsupported:
        print(
            "Skipping custom columns: " + ", ".join(unsupported),
            file=sys.stderr,
        )

    stats = fetch_requested_stats(username, requested, token)
    updated_values = [
        str(stats[metric]) if metric is not None and metric in stats else old_value
        for metric, old_value in zip(field_metrics, values)
    ]
    table = render_table(headers, alignment, updated_values)
    updated = f"{before}{table}{after}"
    if updated == content:
        return False

    readme_path.write_text(updated, encoding="utf-8")
    return True


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--username",
        default=os.getenv("PROFILE_USERNAME") or os.getenv("GITHUB_REPOSITORY_OWNER"),
        help="GitHub username (defaults to PROFILE_USERNAME or GITHUB_REPOSITORY_OWNER)",
    )
    parser.add_argument(
        "--readme",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "README.md",
        help="Path to the README file",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not args.username:
        raise SystemExit(
            "A username is required. Pass --username or set GITHUB_REPOSITORY_OWNER."
        )

    changed = update_readme(args.readme, args.username, os.getenv("GITHUB_TOKEN"))
    state = "updated" if changed else "already up to date"
    print(f"{args.readme} is {state} for @{args.username}.")


if __name__ == "__main__":
    main()
