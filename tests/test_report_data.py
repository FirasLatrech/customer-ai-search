import json
import unittest
from datetime import date

from _cas import CasCase
import report_data


class ReportData(CasCase):
    def data(self, today="2026-12-09"):
        r = self.run_tool("report_data.py", "--today", today)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_empty_workspace(self):
        d = self.data()
        self.assertEqual(d["pipeline"]["total"], 0)
        self.assertEqual(d["open_deals"], [])
        self.assertEqual(d["leads"]["by_fit"], {"high": 0, "medium": 0, "low": 0, "unranked": 0})
        self.assertEqual(sum(f["count"] for f in d["funnel"]), 0)

    def test_aggregates(self):
        self.write_pipeline(
            {"date": "2026-12-01", "company": "A", "key": "a.com", "status": "contacted", "deal_value": "$5000", "next_date": "2026-12-05", "next_step": "follow up"},
            {"date": "2026-12-03", "company": "B", "key": "b.com", "status": "meeting", "deal_value": "10000", "next_date": "2026-12-20"},
            {"date": "2026-12-09", "company": "C", "key": "c.com", "status": "won", "deal_value": "2000"},
            {"date": "2026-12-10", "company": "D", "key": "d.com", "status": "drafted"},
            {"date": "2026-11-20", "company": "E", "key": "e.com", "status": "lost"},
            {"date": "2026-12-02", "company": "F", "key": "f.com", "status": "not_now", "next_date": "2027-01-15"},
        )
        self.write_seen({
            "a.com": {"status": "pitched", "fit": "high"}, "x.com": {"status": "new"},
            "y.com": {"status": "ranked", "fit": "low"},
        })
        d = self.data()
        funnel = {f["status"]: f["count"] for f in d["funnel"]}
        self.assertEqual((funnel["contacted"], funnel["meeting"], funnel["won"], funnel["drafted"], funnel["lost"]), (1, 1, 1, 1, 1))
        self.assertEqual(d["pipeline"]["total"], 6)
        self.assertEqual(d["pipeline"]["open"], 4)
        self.assertEqual(d["pipeline"]["open_value"], 15000)
        self.assertEqual(d["pipeline"]["won_value"], 2000)
        # open deals sorted by next_date, empty last, overdue flagged
        self.assertEqual([x["company"] for x in d["open_deals"]], ["A", "B", "F", "D"])
        self.assertEqual([x["overdue"] for x in d["open_deals"]], [True, False, False, False])
        self.assertEqual(d["open_deals"][0]["next_step"], "follow up")
        # drafted is not outreach; weeks start on Monday
        weeks = {w["week"]: w["count"] for w in d["outreach_by_week"]}
        self.assertEqual(weeks, {"2026-11-16": 1, "2026-11-30": 3, "2026-12-07": 1})
        self.assertEqual(d["leads"]["total"], 3)
        self.assertEqual(d["leads"]["by_fit"], {"high": 1, "medium": 0, "low": 1, "unranked": 1})
        self.assertEqual(d["leads"]["by_status"], {"new": 1, "pitched": 1, "ranked": 1})

    def test_unknown_status_is_kept_and_bad_dates_ignored(self):
        self.write_pipeline({"date": "garbage", "company": "A", "key": "a.com", "status": "weird", "next_date": "soon"})
        d = self.data()
        self.assertIn({"status": "weird", "count": 1}, d["funnel"])
        self.assertEqual(d["outreach_by_week"], [])
        self.assertEqual(d["open_deals"][0]["next_date"], "")

    def test_money_parsing(self):
        self.assertEqual(report_data.parse_money("€12,500.50"), 12500.5)
        self.assertEqual(report_data.parse_money(""), 0.0)
        self.assertEqual(report_data.parse_money("1.2.3"), 0.0)
        for text, want in (("10000-20000", 10000), ("1.234,56", 1234.56), ("1,234.56", 1234.56), ("4,000", 4000),
                           ("€5k", 5000), ("$2.5K", 2500), ("1.234.567", 1234567), ("1,5", 1.5),
                           ("about 3000 eur", 3000), ("n/a", 0), ("tbd", 0), (None, 0)):
            self.assertEqual(report_data.parse_money(text), want, text)

    def test_rates_and_leads_per_week(self):
        statuses = ["contacted"] * 6 + ["replied"] * 2 + ["meeting", "won", "won", "lost", "drafted", "do_not_contact"]
        self.write_pipeline(*[{"date": "2026-12-01", "company": f"C{i}", "key": f"c{i}.com", "status": st}
                              for i, st in enumerate(statuses)])
        self.write_seen({
            "a.com": {"status": "new", "first_seen": "2026-12-01"}, "b.com": {"status": "new", "first_seen": "2026-12-06"},
            "c.com": {"status": "new", "first_seen": "2026-12-07"}, "d.com": {"status": "new", "first_seen": "bad"},
        })
        d = self.data()
        p = d["pipeline"]
        # contacted-or-later = 6 + 2 + 1 + 2 + 1 = 12; replied+meeting+won = 5
        self.assertEqual((p["contacted"], p["replied"], p["won"], p["lost"]), (12, 5, 2, 1))
        self.assertEqual((p["reply_rate"], p["win_rate"]), (0.417, 0.667))
        self.assertEqual(d["leads_by_week"], [{"week": "2026-11-30", "count": 2}, {"week": "2026-12-07", "count": 1}])

    def test_rates_are_null_without_data(self):
        p = self.data()["pipeline"]
        self.assertEqual((p["reply_rate"], p["win_rate"]), (None, None))
        self.assertEqual(self.data()["leads_by_week"], [])

    def test_bad_today(self):
        self.assertEqual(self.run_tool("report_data.py", "--today", "nope").returncode, 1)

    def test_default_today_is_current_date(self):
        r = self.run_tool("report_data.py")
        self.assertEqual(json.loads(r.stdout)["generated"], date.today().isoformat())


if __name__ == "__main__":
    unittest.main()
