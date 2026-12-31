"""
Automated GitHub profile telemetry updater for Salik Kazi (@salik-kazi).

Run daily by .github/workflows/update-profile.yml (or manually anytime).
Uses only Python stdlib — fetches live GitHub stats & the real 53-week
contribution calendar via GitHub GraphQL (when GITHUB_TOKEN is set), with
a clean REST fallback so it never breaks.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_assets as gen  # noqa: E402

USERNAME = os.environ.get("GH_USERNAME", "salik-kazi")
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def api_request(url: str, data: Optional[bytes] = None) -> dict:
    headers = {
        "User-Agent": "salik-kazi-profile-updater",
        "Accept": "application/vnd.github+json",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_rest_stats() -> Tuple[int, int, str]:
    user = api_request(f"https://api.github.com/users/{USERNAME}")
    repos = api_request(f"https://api.github.com/users/{USERNAME}/repos?per_page=100")
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos if not r.get("fork"))
    langs: Dict[str, int] = {}
    for r in repos:
        if r.get("fork"):
            continue
        lang = r.get("language")
        if lang:
            langs[lang] = langs.get(lang, 0) + 1
    top_lang = max(langs, key=langs.get) if langs else "Python"
    return int(user.get("public_repos", 0)), total_stars, top_lang


def fetch_graphql_contributions() -> Optional[Tuple[int, int, List[List[int]]]]:
    if not TOKEN:
        return None
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
    res = api_request("https://api.github.com/graphql", data=payload)
    cal = (
        res.get("data", {})
        .get("user", {})
        .get("contributionsCollection", {})
        .get("contributionCalendar")
    )
    if not cal:
        return None

    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    grid: List[List[int]] = []
    streak = 0
    longest = 0
    for week in cal.get("weeks", [])[-53:]:
        col: List[int] = []
        for day in week.get("contributionDays", []):
            cnt = int(day.get("contributionCount", 0))
            lvl = level_map.get(day.get("contributionLevel", "NONE"), 0)
            col.append(lvl)
            if cnt > 0:
                streak += 1
                longest = max(longest, streak)
            else:
                streak = 0
        while len(col) < 7:
            col.append(0)
        grid.append(col[:7])

    while len(grid) < 53:
        grid.insert(0, [0] * 7)

    return int(cal.get("totalContributions", 0)), longest, grid


def main() -> None:
    stats = {
        "public_repos": 5,
        "total_stars": 3,
        "contributions_year": 33,
        "longest_streak": 3,
        "top_language": "Python",
        "updated_at": dt.date.today().isoformat(),
    }
    grid: Optional[List[List[int]]] = None

    try:
        repos, stars, top_lang = fetch_rest_stats()
        stats["public_repos"] = repos
        stats["total_stars"] = stars
        stats["top_language"] = top_lang
        print(f"REST ok: repos={repos}, stars={stars}, top_lang={top_lang}")
    except Exception as exc:
        print(f"REST fallback ({exc})")

    try:
        gql = fetch_graphql_contributions()
        if gql:
            total, longest, grid = gql
            stats["contributions_year"] = total
            stats["longest_streak"] = longest
            print(f"GraphQL ok: contributions={total}, longest_streak={longest}")
        else:
            print("No GITHUB_TOKEN set; using current snapshot for contribution grid.")
    except Exception as exc:
        print(f"GraphQL fallback ({exc})")

    gen.generate_all(stats=stats, grid=grid)


if __name__ == "__main__":
    main()
