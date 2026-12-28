"""Self-contained SVGs for the public profile. Only publish personal repository names."""
from datetime import timedelta
from pathlib import Path
from xml.sax.saxutils import escape
from xml.etree import ElementTree as ET

ASSETS = Path(__file__).parent / "assets"
COLORS = ("#ffb58a", "#b4a3ff", "#73dece", "#ff92b4")
NOTES = (
    "A useful bug report starts with the smallest input that fails.",
    "A good test tells the next reader why the behavior matters.",
    "Design the empty screen before filling it with perfect data.",
    "The best error messages give the reader a next step.",
    "A clear function name saves every caller a trip to the source.",
    "Try the slow connection before you ship the fast demo.",
    "A small tool earns its place the second time you reach for it.",
)


def label(x, y, value, size=22, color="#fdf6ed", anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'text-anchor="{anchor}">{escape(str(value))}</text>')


def svg(title, height, parts):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" '
            f'viewBox="0 0 1000 {height}" font-family="Segoe UI,Arial,sans-serif">'
            f'<title>{escape(title)}</title><rect width="1000" height="{height}" rx="20" fill="#101831"/>\n'
            + "\n".join(parts) + "\n</svg>\n")


def rankings(data):
    rows = []
    for entry in data.get("commitContributionsByRepository", []):
        repo = entry["repository"]
        if repo["isPrivate"] or repo["isFork"]:
            continue
        owner, name = repo["nameWithOwner"].split("/")
        if owner.lower() == "noorshaikh650":
            rows.append((name, entry["contributions"]["totalCount"]))
    return sorted(rows, key=lambda r: (-r[1], r[0]))[:4]


def insights(data):
    languages = data["languages"]
    total = sum(languages.values())
    parts = [label(38, 44, "Languages by code size", 25, COLORS[0]),
             label(534, 44, "Top repositories by commits", 25, COLORS[1]),
             '<path d="M500 24v200" stroke="#364265"/>']
    for i, (name, size) in enumerate(sorted(languages.items(), key=lambda v: -v[1])[:4]):
        y = 88 + 41*i
        pct = 100 * size / max(1, total)
        parts += [label(38, y, name[:16], 20),
                  f'<rect x="227" y="{y-13}" width="142" height="12" rx="6" fill="#344061"/>',
                  f'<rect x="227" y="{y-13}" width="{1.42*pct:.2f}" height="12" rx="6" fill="{COLORS[i]}"/>',
                  label(466, y, f"{pct:.1f}%", 19, "#dedbf7", "end")]
    rows = rankings(data)
    for i, (name, count) in enumerate(rows):
        y = 88 + 41*i
        short = name if len(name) <= 26 else name[:25] + "…"
        parts += [label(534, y, short, 20), label(955, y, count, 21, COLORS[1], "end")]
    if not rows:
        parts.append(label(534, 91, "No public commits in this period", 20))
    return svg("Public repositories I own, excluding forks", 248, parts)


def calendar(dates, values):
    offset = (dates[0].weekday() + 1) % 7
    parts = []
    points = []
    for i, value in enumerate(values):
        col, row = divmod(i + offset, 7)
        x, y = 25 + 18*col, 26 + 18*row
        color = ("#263154", "#62568e", "#a087dd", "#f18f97", "#ffc08e")[
            sum(value >= n for n in (1, 3, 6, 10))]
        parts.append(f'<rect x="{x}" y="{y}" width="14" height="14" rx="4" fill="{color}">'
                     f'<title>{dates[i]} • {value}</title></rect>')
        if value:
            points.append((x+7, y+7))
    if len(points) > 1:
        # Travel between active days, then retrace the route without a jump.
        path = "M" + " L".join(f"{x} {y}" for x, y in points + points[-2::-1])
        parts.append('<style>@media (prefers-reduced-motion:reduce){.snake{display:none}}</style>')
        for i in range(9, -1, -1):
            color = "#fff1cb" if i == 0 else "#69e6d2"
            parts.append(f'<circle class="snake" cx="0" cy="0" r="{7-i*.35:.2f}" '
                         f'fill="{color}" opacity="{1-i*.065:.2f}"><animateMotion '
                         f'dur="32s" begin="{-2+i*.14:.2f}s" repeatCount="indefinite" path="{path}"/></circle>')
    return svg("Contribution snake visiting active days", 174, parts)


def trophies(values):
    streak = 0
    for value in reversed(values):
        if not value:
            break
        streak += 1
    best = max(sum(values[i:i+7]) for i in range(len(values)-6))
    metrics = [("Current streak", f"{streak}d"), ("Best day", max(values)),
               ("Best 7 days", best), ("Active weeks", sum(any(values[i:i+7]) for i in range(1,365,7)))]
    parts = []
    for i, (name, value) in enumerate(metrics):
        x = 125 + 250*i
        parts += [f'<g transform="translate({x} 39)" fill="{COLORS[i]}">'
                  '<path d="M-16-17h32v9q0 18-13 21v8h10v5h-26v-5h10v-8q-13-3-13-21Z"/>'
                  '<path d="M-15-12h-10q0 16 15 17m25-17h10q0 16-15 17" fill="none" stroke="currentColor" '
                  f'color="{COLORS[i]}" stroke-width="4"/>'
                  '<path fill="#101831" d="M0-12l3 6 7 1-5 5 1 7-6-4-6 4 1-7-5-5 7-1Z"/></g>',
                  label(x, 106, value, 32, COLORS[i], "middle"),
                  label(x, 136, name, 20, "#dedbf7", "middle")]
    return svg("Personal GitHub milestones", 160, parts)


def build(today, data):
    days = {d["date"]: d["contributionCount"] for week in data["contributionCalendar"]["weeks"]
            for d in week["contributionDays"]}
    dates = [today - timedelta(days=i) for i in reversed(range(365))]
    values = [days[str(d)] for d in dates]
    quote = NOTES[today.toordinal() % len(NOTES)]
    cards = {"snake": calendar(dates, values), "insights": insights(data),
             "trophies": trophies(values),
             "quote": svg("Daily developer note", 88, [label(30, 66, "“", 68, COLORS[0]),
                                                      label(85, 52, quote, 24)])}
    for name, contents in cards.items():
        ET.fromstring(contents)
        (ASSETS / f"{name}.svg").write_text(contents, encoding="utf-8")
