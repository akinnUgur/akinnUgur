"""Contribution activity from GitHub and the K it selects."""

from __future__ import annotations

import datetime as dt
import json
import statistics
import urllib.error
import urllib.request

GRAPHQL_URL = "https://api.github.com/graphql"
QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""
K_LEVELS = (4, 8, 12, 16)


def fetch_calendar(login: str, token: str) -> dict:
    """The user's contribution calendar (the last year), as GitHub's GraphQL API returns it."""
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=body,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "akinnUgur-profile"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
    except urllib.error.URLError as e:
        raise RuntimeError(f"GitHub GraphQL request failed: {e}") from e
    if data.get("errors"):
        raise RuntimeError(f"GitHub GraphQL errors: {data['errors']}")
    user = (data.get("data") or {}).get("user")
    if not user:
        raise RuntimeError(f"user {login!r} not found")
    return user["contributionsCollection"]["contributionCalendar"]


def daily_counts(calendar: dict) -> dict[dt.date, int]:
    return {
        dt.date.fromisoformat(day["date"]): int(day["contributionCount"])
        for week in calendar["weeks"]
        for day in week["contributionDays"]
    }


def _window(counts: dict[dt.date, int], end: dt.date) -> int:
    return sum(counts.get(end - dt.timedelta(days=i), 0) for i in range(7))


def last_7_days(counts: dict[dt.date, int], today: dt.date) -> int:
    return _window(counts, today)


def weekly_history(counts: dict[dt.date, int], today: dt.date, weeks: int = 52) -> list[int]:
    """7-day sums ending on each of the previous `weeks` same weekdays (most recent first)."""
    return [_window(counts, today - dt.timedelta(days=7 * w)) for w in range(1, weeks + 1)]


def pick_k(week_total: int, history: list[int]) -> int:
    """K by the quartiles of the user's own weekly history: quiet week 4, busiest quarter 16."""
    q = statistics.quantiles(history, n=4) if len(history) >= 2 else [0, 0, 0]
    if max(q) == 0:
        return K_LEVELS[0] if week_total == 0 else K_LEVELS[-1]
    for level, threshold in zip(K_LEVELS, q):
        if week_total <= threshold:
            return level
    return K_LEVELS[-1]
