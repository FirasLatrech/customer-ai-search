import re
import unittest

from _cas import CasCase


class HtmlReport(CasCase):
    def test_default_output_path_and_empty_report(self):
        r = self.run_tool("html_report.py", "--today", "2026-12-09")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = self.root / "reports" / "pipeline.html"
        self.assertEqual(r.stdout.splitlines(), [str(out), "open 0 | contacted 0 | reply rate n/a | won 0"])
        html = out.read_text(encoding="utf-8")
        self.assertTrue(html.startswith("<!DOCTYPE html>"))
        self.assertIn("No open deals.", html)
        self.assertIn("Funnel by status", html)

    def test_content_and_offline(self):
        self.write_pipeline(
            {"date": "2026-12-01", "company": "Acme", "key": "acme.com", "status": "contacted", "deal_value": "5000", "next_date": "2026-12-05", "next_step": "call"},
            {"date": "2026-12-02", "company": "Beta", "key": "beta.com", "status": "won"},
        )
        self.write_seen({"a.com": {"status": "ranked", "fit": "high"}})
        self.run_tool("html_report.py", "--today", "2026-12-09", "--out", "reports/x.html")
        html = (self.root / "reports" / "x.html").read_text(encoding="utf-8")
        for needle in ("Acme", "2026-12-05", 'class="over"', "<svg", "contacted", "won"):
            self.assertIn(needle, html)
        self.assertNotIn("Beta</td>", html)  # won is not an open deal
        self.assertIsNone(re.search(r"(src|href)=[\"']?(https?:)?//", html))
        self.assertNotIn("<script", html)
        self.assertNotIn("@import", html)

    def test_escapes_untrusted_text(self):
        self.write_pipeline({"date": "2026-12-01", "company": "<script>alert(1)</script>", "key": "x.com", "status": "replied", "next_step": "<img src=x>"})
        self.run_tool("html_report.py", "--today", "2026-12-09")
        html = (self.root / "reports" / "pipeline.html").read_text(encoding="utf-8")
        self.assertNotIn("<script>alert", html)
        self.assertNotIn("<img src=x>", html)
        self.assertIn("&lt;script&gt;", html)

    def test_absolute_out_and_overwrite(self):
        out = self.root / "elsewhere" / "r.html"
        for _ in range(2):
            r = self.run_tool("html_report.py", "--out", str(out))
            self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(out.exists())
        self.assertEqual([p.name for p in out.parent.iterdir()], ["r.html"])

    def test_summary_line_and_rates_in_report(self):
        rows = [{"date": "2026-12-01", "company": f"C{i}", "key": f"c{i}.com", "status": st}
                for i, st in enumerate(["contacted"] * 6 + ["replied"] * 2 + ["won", "lost", "drafted"])]
        self.write_pipeline(*rows)
        self.write_seen({"a.com": {"status": "new", "first_seen": "2026-12-02"}})
        r = self.run_tool("html_report.py", "--today", "2026-12-09")
        self.assertEqual(r.stdout.splitlines()[1], "open 9 | contacted 10 | reply rate 30% | won 1")
        html = (self.root / "reports" / "pipeline.html").read_text(encoding="utf-8")
        for needle in ("reply rate", "30%", "win rate", "50%", "Leads found per week"):
            self.assertIn(needle, html)

    def test_out_expands_tilde(self):
        import os
        env = dict(os.environ, CAS_ROOT=str(self.root), HOME=str(self.root))
        import subprocess, sys
        from _cas import TOOLS
        r = subprocess.run([sys.executable, str(TOOLS / "html_report.py"), "--out", "~/r.html"],
                           capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.splitlines()[0], str(self.root / "r.html"))
        self.assertTrue((self.root / "r.html").exists())
        self.assertFalse((self.root / "~").exists())

    def test_bad_today(self):
        self.assertEqual(self.run_tool("html_report.py", "--today", "x").returncode, 1)


if __name__ == "__main__":
    unittest.main()
