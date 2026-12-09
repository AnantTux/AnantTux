"""Generate a 495x195 dark-mode GitHub stats SVG for anant-unbound."""

import json
import os
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "anant-unbound")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_PATH = Path(__file__).resolve().parents[2] / "assets" / "github-stats.svg"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        stargazerCount
      }
    }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      totalPullRequestContributions
      totalIssueContributions
      totalRepositoriesWithContributedCommits
    }
    pullRequests(first: 1) {
      totalCount
    }
    issues(first: 1) {
      totalCount
    }
    repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, REPOSITORY]) {
      totalCount
    }
  }
}
"""


def fetch_stats() -> dict:
    if not TOKEN:
        raise RuntimeError("GITHUB_TOKEN environment variable is required")

    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "anant-unbound-Stats-Generator",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    if "errors" in data:
        raise RuntimeError(f"GraphQL errors: {data['errors']}")

    user = data["data"]["user"]
    repos = user["repositories"]
    contrib = user["contributionsCollection"]
    stars = sum(r["stargazerCount"] for r in repos["nodes"])
    commits = contrib["totalCommitContributions"] + contrib["restrictedContributionsCount"]

    return {
        "name": user.get("name") or USERNAME,
        "stars": stars,
        "commits": commits,
        "prs": user["pullRequests"]["totalCount"],
        "issues": user["issues"]["totalCount"],
        "contributed_to": user["repositoriesContributedTo"]["totalCount"],
        "public_repos": repos["totalCount"],
    }


def render_svg(stats: dict) -> str:
    # 495x195 viewBox matches streak-stats.demolab.com pixel-for-pixel
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="495" height="195" viewBox="0 0 495 195" fill="none" role="img" aria-label="{stats['name']}'s GitHub Stats">
  <style>
    .header {{ font: 600 18px 'Segoe UI', Ubuntu, Sans-Serif; fill: #58a6ff; }}
    .stat {{ font: 600 14px 'Segoe UI', Ubuntu, Sans-Serif; fill: #c9d1d9; }}
    .bold {{ font-weight: 700; }}
    .ring-num {{ font: 800 26px 'Segoe UI', Ubuntu, Sans-Serif; fill: #e6edf3; }}
    .ring-sub {{ font: 600 11px 'Segoe UI', Ubuntu, Sans-Serif; fill: #8b949e; }}
  </style>

  <rect x="0.5" y="0.5" rx="4.5" width="494" height="194" fill="#0d1117" stroke="#30363d"/>

  <text x="25" y="36" class="header">{stats['name']}'s GitHub Stats</text>

  <!-- Total Stars -->
  <g transform="translate(25, 58)">
    <path d="M8 1.5l1.95 3.95 4.36.63-3.15 3.07.74 4.34L8 11.44l-3.9 2.05.74-4.34L1.69 6.08l4.36-.63L8 1.5z" stroke="#2dd4bf" stroke-width="1.4" stroke-linejoin="round" fill="none"/>
    <text x="25" y="12" class="stat">Total Stars Earned:</text>
    <text x="215" y="12" class="stat bold">{stats['stars']}</text>
  </g>

  <!-- Total Commits -->
  <g transform="translate(25, 83)">
    <circle cx="8" cy="8" r="6" stroke="#2dd4bf" stroke-width="1.4" fill="none"/>
    <path d="M8 4.8V8l2.2 1.6" stroke="#2dd4bf" stroke-width="1.4" stroke-linecap="round"/>
    <text x="25" y="12" class="stat">Total Commits (last year):</text>
    <text x="215" y="12" class="stat bold">{stats['commits']}</text>
  </g>

  <!-- Total PRs -->
  <g transform="translate(25, 108)">
    <circle cx="4.5" cy="4" r="1.7" stroke="#2dd4bf" stroke-width="1.4" fill="none"/>
    <circle cx="4.5" cy="12" r="1.7" stroke="#2dd4bf" stroke-width="1.4" fill="none"/>
    <circle cx="12" cy="12" r="1.7" stroke="#2dd4bf" stroke-width="1.4" fill="none"/>
    <path d="M4.5 5.7v4.6M12 10.3V6.5a2 2 0 0 0-2-2H8.2" stroke="#2dd4bf" stroke-width="1.4" stroke-linecap="round"/>
    <text x="25" y="12" class="stat">Total PRs:</text>
    <text x="215" y="12" class="stat bold">{stats['prs']}</text>
  </g>

  <!-- Total Issues -->
  <g transform="translate(25, 133)">
    <circle cx="8" cy="8" r="6" stroke="#2dd4bf" stroke-width="1.4" fill="none"/>
    <circle cx="8" cy="8" r="1" fill="#2dd4bf"/>
    <text x="25" y="12" class="stat">Total Issues:</text>
    <text x="215" y="12" class="stat bold">{stats['issues']}</text>
  </g>

  <!-- Contributed to -->
  <g transform="translate(25, 158)">
    <path d="M3.5 2.5h8.5v11H3.5a1.5 1.5 0 0 1-1.5-1.5V4a1.5 1.5 0 0 1 1.5-1.5z" stroke="#2dd4bf" stroke-width="1.4" fill="none"/>
    <path d="M5.5 2.5v11" stroke="#2dd4bf" stroke-width="1.4"/>
    <text x="25" y="12" class="stat">Contributed to (last year):</text>
    <text x="215" y="12" class="stat bold">{stats['contributed_to']}</text>
  </g>

  <!-- Right summary ring (matches Streak card ring + label style) -->
  <g transform="translate(405, 92)">
    <circle cx="0" cy="0" r="36" stroke="#30363d" stroke-width="5.5" fill="none"/>
    <circle cx="0" cy="0" r="36" stroke="#2dd4bf" stroke-width="5.5" stroke-linecap="round" stroke-dasharray="176 50" transform="rotate(-90)" fill="none"/>
    <text x="0" y="9" text-anchor="middle" class="ring-num">{stats['public_repos']}</text>
    <text x="0" y="58" text-anchor="middle" class="ring-sub" style="fill: #58a6ff; font-size: 12px;">Public Repos</text>
  </g>
</svg>
"""


def main() -> None:
    stats = fetch_stats()
    svg = render_svg(stats)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Generated {OUT_PATH} for {USERNAME}: {stats}")


if __name__ == "__main__":
    main()
