import datetime as dt
import unittest
import xml.etree.ElementTree as ET
import dashboard as d


class DashboardTests(unittest.TestCase):
    def test_filter(self):
        rows = [{"repository": {"nameWithOwner": name, "isPrivate": private, "isFork": fork},
                 "contributions": {"totalCount": 2}}
                for name, private, fork in [("noorshaikh650/a", True, False),
                                            ("noorshaikh650/b", False, True),
                                            ("elsewhere/c", False, False),
                                            ("noorshaikh650/d", False, False)]]
        data = {"commitContributionsByRepository": rows, "languages": {"A&B": 123}}
        self.assertEqual(d.rankings(data), [("d", 2)])
        ET.fromstring(d.insights(data))

    def test_calendar(self):
        for values in [[0]*365, [1]*365]:
            root = ET.fromstring(d.calendar([dt.date(2026, 1, 1) + dt.timedelta(days=i)
                                             for i in range(365)], values))
            self.assertEqual(len(root.findall("{*}rect")), 366)
            self.assertEqual(bool(root.findall(".//{*}animateMotion")), bool(values[0]))
            ET.fromstring(d.trophies(values))
