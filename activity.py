"""Regenerate the public profile card using GitHub Actions' built-in token."""
import datetime as dt
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

QUERY = """
query($start: DateTime!, $end: DateTime!, $after: String) {
  user(login: "noorshaikh650") {
    repositories(first: 100, after: $after, privacy: PUBLIC, ownerAffiliations: [OWNER]) {
      totalCount
      nodes {
        name isFork stargazerCount
        languages(first: 50, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
      pageInfo { hasNextPage endCursor }
    }
    contributionsCollection(from: $start, to: $end) {
      totalCommitContributions totalPullRequestContributions
      totalIssueContributions totalPullRequestReviewContributions
      commitContributionsByRepository(maxRepositories: 100) {
        repository { nameWithOwner isPrivate isFork }
        contributions { totalCount }
      }
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""

def fetch(today):
    start = today - dt.timedelta(days=364)
    variables = dict(start=f"{start}T00:00:00Z", end=f"{today}T23:59:59Z", after=None)
    stars = 0
    languages = {}
    while True:
        request = Request("https://api.github.com/graphql",
            data=json.dumps(dict(query=QUERY, variables=variables)).encode(),
            headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                     "Content-Type": "application/json", "User-Agent": "noor-profile"})
        with urlopen(request, timeout=30) as response:
            result = json.load(response)
        if result.get("errors"):
            raise RuntimeError(result["errors"])
        user = result["data"]["user"]
        repos = user["repositories"]
        stars += sum(r["stargazerCount"] for r in repos["nodes"] if not r["isFork"])
        for repo in repos["nodes"]:
            if not repo["isFork"]:
                for edge in repo["languages"]["edges"]:
                    name = edge["node"]["name"]
                    languages[name] = languages.get(name, 0) + edge["size"]
        if not repos["pageInfo"]["hasNextPage"]:
            user["contributionsCollection"]["languages"] = languages
            return repos["totalCount"], stars, user["contributionsCollection"]
        variables["after"] = repos["pageInfo"]["endCursor"]


def render(today, count, stars, data):
    start = today - dt.timedelta(days=364)
    days = {dt.date.fromisoformat(day["date"]): day["contributionCount"]
            for week in data["contributionCalendar"]["weeks"]
            for day in week["contributionDays"]}
    dates = [start + dt.timedelta(days=i) for i in range(365)]
    if any(date not in days for date in dates):
        raise ValueError("Incomplete contribution history")

    values = [days[date] for date in dates]
    streak = longest = 0
    for value in values:
        streak = streak + 1 if value else 0
        longest = max(streak, longest)

    metrics = [("Contributions", sum(values)), ("Active days", sum(v > 0 for v in values)),
               ("Longest streak", "1 day" if longest == 1 else f"{longest} days"), ("Public repos", count)]
    breakdown = [("commits", "totalCommitContributions"), ("PRs", "totalPullRequestContributions"),
                 ("issues", "totalIssueContributions"), ("reviews", "totalPullRequestReviewContributions")]
    details = [f"{data[key]:,} {name[:-1] if data[key] == 1 else name}" for name, key in breakdown if data.get(key, 0)]
    if stars:
        details.append("1 star earned" if stars == 1 else f"{stars:,} stars earned")
    height = 320
    title = ", ".join(f"{name}: {value}" for name, value in metrics)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}" font-family="Segoe UI,Arial,sans-serif">',
        f'<title>{start} to {today} • {title}</title>',
        f'<rect width="1000" height="{height}" rx="20" fill="#101831"/>',
    ]

    def label(x, y, value, size=19, color="#c7c7e2", weight=400, anchor="start"):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" '
                     f'font-size="{size}" font-weight="{weight}">{value}</text>')

    for i, (name, value) in enumerate(metrics):
        x = 45 + 237 * i
        label(x, 62, f"{value:,}" if isinstance(value, int) else value,
              38, "#ffbc94" if i == 0 else "#fff8f0", 700)
        label(x, 93, name, 21)

    # Keep the last 52 bars aligned to complete seven-day intervals.
    weeks = [values[:1]] + [values[i:i+7] for i in range(1, 365, 7)]
    peak = max(1, max(map(sum, weeks)))
    offset = 0
    for i, week in enumerate(weeks):
        value = sum(week)
        h = max(4, round(91 * value / peak))
        color = "#ffb18c" if value == peak else "#a99bfa" if value else "#394264"
        period = f"{dates[offset]} to {dates[offset + len(week) - 1]}"
        parts.append(f'<rect x="{45 + i*17.25}" y="{212-h}" width="12" height="{h}" '
                     f'rx="3" fill="{color}"><title>{period}: {value}</title></rect>')
        offset += len(week)
    label(45, 244, start.strftime("%d %b %Y"))
    label(500, 244, "Weekly contributions", anchor="middle")
    label(955, 244, today.strftime("%d %b %Y"), anchor="end")
    parts.append('<path d="M45 264H955" stroke="#35415e"/>')
    label(955, 299, f"Updated {today:%d %b %Y} UTC", 18, "#73dece", anchor="end")
    if details:
        label(500, 292, "   ·   ".join(details), 21, "#fff8f0", anchor="middle")
    return "\n".join(parts + ["</svg>", ""])


if __name__ == "__main__":
    today = dt.datetime.now(dt.timezone.utc).date()
    from dashboard import build
    count, stars, data = fetch(today)
    card = render(today, count, stars, data)
    build(today, data)
    Path(__file__).with_name("assets").joinpath("activity.svg").write_text(card, encoding="utf-8")
