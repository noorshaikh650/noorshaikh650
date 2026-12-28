import datetime as dt
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from activity import render


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.today = dt.date(2024, 3, 1)
        self.days = [
            {"date": (self.today - dt.timedelta(days=i)).isoformat(), "contributionCount": 0}
            for i in range(366)
        ]
        self.data = {"contributionCalendar": {"weeks": [{"contributionDays": self.days}]}}

    def card(self):
        return ET.fromstring(render(self.today, 17, 0, self.data))

    def test_window_and_streak(self):
        for i in [0, 1, 3, 364, 365]:
            self.days[i]["contributionCount"] = 2
        self.data["totalCommitContributions"] = 6
        self.data["totalPullRequestContributions"] = 1
        root = self.card()
        self.assertIn("Contributions: 8, Active days: 4, Longest streak: 2 days", root[0].text)
        bars = root.findall("{*}rect")[1:]
        self.assertEqual(len(bars), 53)
        self.assertEqual(sum(int(bar[0].text.split(": ")[1]) for bar in bars), 8)
        self.assertIn("6 commits   ·   1 PR", root[-1].text)
        self.assertNotIn("1 PRs", root[-1].text)

    def test_quiet_year(self):
        self.assertIn("Active days: 0", self.card()[0].text)

    def test_refresh_date_and_empty_counts(self):
        self.data["totalIssueContributions"] = 0
        text = " ".join(self.card().itertext())
        self.assertIn("Updated 01 Mar 2024 UTC", text)
        self.assertNotIn("0 issues", text)

    def test_missing_day(self):
        self.days.pop(100)
        with self.assertRaises(ValueError):
            self.card()

    def test_local_links_and_graphics(self):
        readme = Path("README.md").read_text(encoding="utf-8")
        for link in re.findall(r"\]\(([^)]+)\)", readme):
            if ":" not in link:
                self.assertTrue(Path(link).is_file(), link)
        for name in ("mumbai", "intro", "activity", "snake", "insights", "trophies", "quote"):
            self.assertTrue(ET.parse(f"assets/{name}.svg").getroot().findtext("{*}title"))
