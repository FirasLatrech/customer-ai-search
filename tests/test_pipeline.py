import csv
import json
import unittest
from datetime import date

from _cas import CasCase, HEADER


class Pipeline(CasCase):
    def add(self, row, *extra):
        return self.run_tool("pipeline.py", "add", "--row", json.dumps(row), *extra)

    def rows(self):
        with (self.root / "pipeline.csv").open(encoding="utf-8", newline="") as h:
            return list(csv.DictReader(h))

    def test_add_creates_file_with_exact_header_and_derives_key(self):
        r = self.add({"company": "Acme", "website": "https://www.acme.com", "status": "drafted", "channel": "email"})
        self.assertEqual(r.returncode, 0, r.stderr)
        text = (self.root / "pipeline.csv").read_text(encoding="utf-8")
        self.assertEqual(text.splitlines()[0], HEADER)
        row = self.rows()[0]
        self.assertEqual((row["key"], row["date"], row["status"]), ("acme.com", date.today().isoformat(), "drafted"))

    def test_add_strips_commas_quotes_newlines(self):
        self.add({"company": "Acme", "key": "acme.com", "status": "drafted", "notes": 'said "hi", then\nleft', "next_step": "call, then email"})
        row = self.rows()[0]
        self.assertEqual(row["notes"], "said hi then left")
        self.assertEqual(row["next_step"], "call then email")
        self.assertEqual(len((self.root / "pipeline.csv").read_text(encoding="utf-8").splitlines()), 2)

    def test_add_refuses_open_or_dnc_key_unless_forced(self):
        self.add({"company": "A", "key": "a.com", "status": "contacted"})
        r = self.add({"company": "A", "key": "a.com", "status": "drafted"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("a.com", r.stderr)
        self.assertEqual(len(self.rows()), 1)
        self.assertEqual(self.add({"company": "A", "key": "a.com", "status": "drafted"}, "--force").returncode, 0)
        self.assertEqual(len(self.rows()), 2)
        self.add({"company": "N", "key": "n.com", "status": "do_not_contact"})
        self.assertEqual(self.add({"company": "N", "key": "n.com", "status": "drafted"}).returncode, 1)

    def test_add_allows_key_whose_rows_are_all_final(self):
        self.add({"company": "L", "key": "l.com", "status": "lost"})
        self.assertEqual(self.add({"company": "L", "key": "l.com", "status": "drafted"}).returncode, 0)

    def test_add_validation(self):
        for bad in (
            {"company": "A", "status": "bogus"}, {"company": "A", "status": "drafted", "channel": "fax"},
            {"company": "A", "status": "drafted", "next_date": "tomorrow"}, {"company": "A", "status": "drafted", "extra": 1},
            {"status": "drafted"}, {"company": "A"},
        ):
            self.assertEqual(self.add(bad).returncode, 1, bad)
        self.assertFalse((self.root / "pipeline.csv").exists())
        self.assertEqual(self.run_tool("pipeline.py", "add", "--row", "{nope").returncode, 1)

    def test_update_touches_only_given_columns(self):
        self.add({"company": "A", "key": "a.com", "status": "drafted", "notes": "first", "next_step": "send", "contact_name": "Jo"})
        r = self.run_tool("pipeline.py", "update", "--key", "a.com", "--status", "contacted", "--note", "sent, email", "--next-date", "2026-12-14")
        self.assertEqual(r.returncode, 0, r.stderr)
        row = self.rows()[0]
        self.assertEqual((row["status"], row["next_date"], row["next_step"], row["contact_name"]), ("contacted", "2026-12-14", "send", "Jo"))
        self.assertEqual(row["notes"], f"first - sent email {date.today().isoformat()}")

    def test_force_never_overrides_do_not_contact(self):
        self.add({"company": "Acme", "key": "acme.com", "status": "do_not_contact"})
        for row in ({"company": "Acme", "key": "acme.com", "status": "drafted"},
                    {"company": "ACME", "key": "name:acme", "status": "drafted"}):
            r = self.add(row, "--force")
            self.assertNotEqual(r.returncode, 0, row)
        self.assertEqual(len(self.rows()), 1)

    def test_opt_out_flips_open_rows_for_same_company(self):
        self.add({"company": "Acme", "key": "acme.com", "status": "contacted"})
        self.add({"company": "Other", "key": "other.com", "status": "contacted"})
        r = self.add({"company": "ACME", "key": "name:acme", "status": "do_not_contact"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["also_flipped"], ["acme.com"])
        statuses = {row["key"]: row["status"] for row in self.rows()}
        self.assertEqual(statuses, {"acme.com": "do_not_contact", "other.com": "contacted", "name:acme": "do_not_contact"})

    def test_prune_keeps_only_do_not_contact(self):
        self.add({"company": "A", "key": "a.com", "status": "won"})
        self.add({"company": "B", "key": "b.com", "status": "do_not_contact"})
        r = self.run_tool("pipeline.py", "prune", "--keep-dnc")
        self.assertEqual(json.loads(r.stdout), {"kept_do_not_contact": 1, "removed": 1})
        self.assertEqual([row["key"] for row in self.rows()], ["b.com"])

    def test_update_send_date_and_deal_value(self):
        self.add({"company": "A", "key": "a.com", "status": "drafted", "date": "2026-12-01"})
        r = self.run_tool("pipeline.py", "update", "--key", "a.com", "--status", "contacted", "--date", "2026-12-03", "--deal-value", "4,000")
        self.assertEqual(r.returncode, 0, r.stderr)
        row = self.rows()[0]
        self.assertEqual((row["date"], row["deal_value"], row["status"]), ("2026-12-03", "4000", "contacted"))
        bad = self.run_tool("pipeline.py", "update", "--key", "a.com", "--date", "03/12/2026")
        self.assertNotEqual(bad.returncode, 0)

    def test_update_note_on_empty_notes_and_latest_row(self):
        self.add({"company": "A", "key": "a.com", "status": "lost"})
        self.add({"company": "A", "key": "a.com", "status": "drafted"})
        self.run_tool("pipeline.py", "update", "--key", "a.com", "--note", "replied", "--next-step", "book call")
        old, new = self.rows()
        self.assertEqual(old["status"], "lost")
        self.assertEqual(new["notes"], f"replied {date.today().isoformat()}")
        self.assertEqual(new["next_step"], "book call")

    def test_update_errors(self):
        self.add({"company": "A", "key": "a.com", "status": "drafted"})
        for args in (("--key", "zzz.com", "--status", "won"), ("--key", "a.com"), ("--key", "a.com", "--status", "bogus"),
                     ("--key", "a.com", "--next-date", "x")):
            self.assertEqual(self.run_tool("pipeline.py", "update", *args).returncode, 1, args)
        self.assertEqual(self.rows()[0]["status"], "drafted")

    def test_check(self):
        out = json.loads(self.run_tool("pipeline.py", "check", "--key", "a.com").stdout)
        self.assertEqual(out, {"exists": False, "status": None, "do_not_contact": False,
                               "date": None, "notes": None, "matched_by": None})
        self.add({"company": "Acme", "key": "a.com", "status": "contacted"})
        self.add({"company": "N", "key": "n.com", "status": "do_not_contact"})
        out = json.loads(self.run_tool("pipeline.py", "check", "--key", "a.com").stdout)
        self.assertEqual(out, {"exists": True, "status": "contacted", "do_not_contact": False,
                               "date": date.today().isoformat(), "notes": "", "matched_by": "key"})
        out = json.loads(self.run_tool("pipeline.py", "check", "--key", "other.com", "--company", " N ").stdout)
        self.assertEqual((out["exists"], out["status"], out["do_not_contact"], out["matched_by"]),
                         (True, "do_not_contact", True, "company"))

    def test_check_company_by_casefold_slug_and_any_dnc_row(self):
        self.add({"company": "Acme Inc", "key": "acme.com", "status": "contacted", "notes": "hello"})
        self.add({"company": "Acme Inc", "key": "acme.io", "status": "do_not_contact"}, "--force")
        out = json.loads(self.run_tool("pipeline.py", "check", "--key", "zzz.com", "--company", "ACME, inc.").stdout)
        self.assertEqual((out["exists"], out["matched_by"], out["do_not_contact"], out["status"]),
                         (True, "company", True, "do_not_contact"))
        out = json.loads(self.run_tool("pipeline.py", "check", "--key", "acme.com", "--company", "Acme Inc").stdout)
        self.assertEqual((out["matched_by"], out["do_not_contact"]), ("key", True))
        out = json.loads(self.run_tool("pipeline.py", "check", "--key", "acme.com").stdout)
        # The same-company opt-out flipped the open acme.com row too.
        self.assertEqual((out["matched_by"], out["do_not_contact"], out["status"]), ("key", True, "do_not_contact"))
        self.assertTrue(out["notes"].startswith("hello - opt-out recorded under acme.io"))

    def test_check_empty_company_matches_nothing(self):
        self.write_pipeline({"company": "", "key": "a.com", "status": "contacted"})
        out = json.loads(self.run_tool("pipeline.py", "check", "--key", "zzz.com", "--company", "").stdout)
        self.assertFalse(out["exists"])

    def test_add_row_file_and_exclusivity(self):
        path = self.write_json("row.json", {"company": "Filed", "key": "filed.com", "status": "drafted"})
        r = self.run_tool("pipeline.py", "add", "--row-file", str(path))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.rows()[0]["key"], "filed.com")
        both = self.run_tool("pipeline.py", "add", "--row", "{}", "--row-file", str(path))
        self.assertEqual(both.returncode, 2)
        self.assertEqual(self.run_tool("pipeline.py", "add").returncode, 2)
        bad = self.write("bad.json", "[1]")
        self.assertEqual(self.run_tool("pipeline.py", "add", "--row-file", str(bad)).returncode, 1)
        self.assertEqual(self.run_tool("pipeline.py", "add", "--row-file", str(self.root / "nope.json")).returncode, 1)

    def test_add_refuses_dnc_company_slug_with_other_key(self):
        self.add({"company": "Acme Inc", "key": "acme.com", "status": "do_not_contact"})
        r = self.add({"company": "ACME, Inc.", "key": "acme.io", "status": "drafted"})
        self.assertEqual(r.returncode, 1)
        self.assertIn("do_not_contact", r.stderr)
        self.assertEqual(len(self.rows()), 1)
        self.assertEqual(self.add({"company": "Other", "key": "other.io", "status": "drafted"}).returncode, 0)

    def test_update_fields_file(self):
        self.add({"company": "A", "key": "a.com", "status": "drafted", "date": "2026-12-01"})
        path = self.write_json("f.json", {"status": "contacted", "note": "sent", "next_step": "wait",
                                          "next_date": "2026-12-14", "date": "2026-12-03", "deal_value": 4000})
        r = self.run_tool("pipeline.py", "update", "--key", "a.com", "--fields-file", str(path))
        self.assertEqual(r.returncode, 0, r.stderr)
        row = self.rows()[0]
        self.assertEqual((row["status"], row["next_step"], row["next_date"], row["date"], row["deal_value"]),
                         ("contacted", "wait", "2026-12-14", "2026-12-03", "4000"))
        self.assertEqual(row["notes"], f"sent {date.today().isoformat()}")

    def test_update_fields_file_errors(self):
        self.add({"company": "A", "key": "a.com", "status": "drafted"})
        good = self.write_json("g.json", {"note": "x"})
        mixed = self.run_tool("pipeline.py", "update", "--key", "a.com", "--status", "won", "--fields-file", str(good))
        self.assertEqual(mixed.returncode, 1)
        for name, data in (("unknown", {"company": "B"}), ("status", {"status": "bogus"}),
                           ("date", {"next_date": "x"}), ("empty", {}), ("list", [1])):
            path = self.write_json(f"{name}.json", data)
            r = self.run_tool("pipeline.py", "update", "--key", "a.com", "--fields-file", str(path))
            self.assertEqual(r.returncode, 1, name)
        self.assertEqual(self.rows()[0]["status"], "drafted")
        self.assertEqual(self.rows()[0]["notes"], "")

    def test_update_refuses_status_change_on_dnc_row_but_allows_note(self):
        self.add({"company": "N", "key": "n.com", "status": "do_not_contact"})
        r = self.run_tool("pipeline.py", "update", "--key", "n.com", "--status", "contacted")
        self.assertEqual(r.returncode, 1)
        self.assertIn("do_not_contact", r.stderr)
        path = self.write_json("s.json", {"status": "drafted", "note": "x"})
        self.assertEqual(self.run_tool("pipeline.py", "update", "--key", "n.com", "--fields-file", str(path)).returncode, 1)
        self.assertEqual(self.rows()[0]["status"], "do_not_contact")
        self.assertEqual(self.rows()[0]["notes"], "")
        r = self.run_tool("pipeline.py", "update", "--key", "n.com", "--note", "asked to stop")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.rows()[0]["status"], "do_not_contact")
        self.assertIn("asked to stop", self.rows()[0]["notes"])

    def test_list_and_open(self):
        self.add({"company": "A", "key": "a.com", "status": "contacted"})
        self.add({"company": "B", "key": "b.com", "status": "won"})
        self.add({"company": "N", "key": "n.com", "status": "not_now"})
        self.assertEqual(len(json.loads(self.run_tool("pipeline.py", "list").stdout)), 3)
        opened = json.loads(self.run_tool("pipeline.py", "list", "--open").stdout)
        self.assertEqual([r["key"] for r in opened], ["a.com", "n.com"])

    def test_list_without_file_is_empty(self):
        self.assertEqual(json.loads(self.run_tool("pipeline.py", "list").stdout), [])

    def test_existing_file_rows_survive_a_write(self):
        self.write_pipeline({"date": "2026-12-01", "company": "Old", "key": "old.com", "status": "replied", "notes": "keep me"})
        self.add({"company": "New", "key": "new.com", "status": "drafted"})
        rows = self.rows()
        self.assertEqual([r["key"] for r in rows], ["old.com", "new.com"])
        self.assertEqual(rows[0]["notes"], "keep me")


if __name__ == "__main__":
    unittest.main()
