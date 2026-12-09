import json
import unittest
from datetime import date

from _cas import CasCase


class FindState(CasCase):
    def hits(self, *hits):
        return str(self.write_json("hits.json", list(hits)))

    def candidates(self, *hits):
        r = self.run_tool("find_state.py", "candidates", "--results", self.hits(*hits))
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_selected_hits_get_a_key(self):
        out = self.candidates({"company": "Acme", "website": "https://www.acme.com"}, {"company": "Beta Co"})
        self.assertEqual([h["key"] for h in out["selected"]], ["acme.com", "name:beta-co"])
        for name in ("skipped_seen", "skipped_pipeline", "skipped_dnc", "invalid"):
            self.assertEqual(out[name], [])

    def test_missing_state_files_are_empty(self):
        self.assertEqual(len(self.candidates({"company": "Acme"})["selected"]), 1)

    def test_seen_pipeline_and_dnc_are_skipped(self):
        self.write_seen({"seen.com": {"company": "Seen"}})
        self.write_pipeline(
            {"company": "Piped", "key": "piped.com", "status": "contacted"},
            {"company": "Nope", "key": "nope.com", "status": "do_not_contact"},
            {"company": "NoKey", "website": "https://nokey.io", "status": "replied"},
        )
        out = self.candidates(
            {"company": "Seen", "website": "seen.com"}, {"company": "Piped", "website": "piped.com"},
            {"company": "Nope", "website": "nope.com"}, {"company": "NoKey", "website": "nokey.io"},
            {"company": "Fresh", "website": "fresh.com"},
        )
        self.assertEqual([h["key"] for h in out["selected"]], ["fresh.com"])
        self.assertEqual([h["key"] for h in out["skipped_seen"]], ["seen.com"])
        self.assertEqual(sorted(h["key"] for h in out["skipped_pipeline"]), ["nokey.io", "piped.com"])
        self.assertEqual([h["key"] for h in out["skipped_dnc"]], ["nope.com"])

    def test_dnc_wins_over_other_rows_of_the_same_key(self):
        self.write_pipeline(
            {"company": "X", "key": "x.com", "status": "contacted"},
            {"company": "X", "key": "x.com", "status": "do_not_contact"},
        )
        out = self.candidates({"company": "X", "website": "x.com"})
        self.assertEqual(len(out["skipped_dnc"]), 1)

    def test_repeat_in_batch_counts_as_seen(self):
        out = self.candidates({"company": "A", "website": "a.com"}, {"company": "A again", "website": "https://a.com/x"})
        self.assertEqual(len(out["selected"]), 1)
        self.assertEqual(len(out["skipped_seen"]), 1)

    def test_invalid_hits(self):
        out = self.candidates("text", {"website": ""}, {"company": 5}, {"company": "A", "source": "twitter"})
        self.assertEqual([i["index"] for i in out["invalid"]], [0, 1, 2, 3])
        self.assertEqual(out["selected"], [])

    def test_results_object_form_and_bad_file(self):
        path = self.write_json("o.json", {"results": [{"company": "A"}]})
        r = self.run_tool("find_state.py", "candidates", "--results", str(path))
        self.assertEqual(len(json.loads(r.stdout)["selected"]), 1)
        self.assertEqual(self.run_tool("find_state.py", "candidates", "--results", str(self.root / "no.json")).returncode, 1)
        self.write("bad.json", "{")
        self.assertEqual(self.run_tool("find_state.py", "candidates", "--results", str(self.root / "bad.json")).returncode, 1)

    def test_record_writes_entries_and_keeps_existing(self):
        self.write_seen({"old.com": {"company": "Old", "status": "ranked", "score": 80}})
        hit = {"company": "Acme", "website": "https://acme.com", "source": "cli:dir", "signal": "hiring SDRs",
               "country": "FR", "contact": {"name": "Jo", "role": "CEO"}}
        r = self.run_tool("find_state.py", "record", "--results", self.hits(hit, {"company": "Old", "website": "old.com"}))
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual(out["added"], ["acme.com"])
        self.assertEqual(len(out["skipped_seen"]), 1)
        leads = self.seen()["leads"]
        self.assertEqual(leads["old.com"]["score"], 80)
        entry = leads["acme.com"]
        self.assertEqual(entry["status"], "new")
        self.assertEqual(entry["source"], "cli:dir")
        self.assertEqual(entry["first_seen"], date.today().isoformat())
        self.assertEqual(entry["contact"], {"name": "Jo", "role": "CEO", "profile_url": ""})
        self.assertIsNone(entry["fit"])
        self.assertEqual(self.seen()["version"], 1)

    def test_record_status_and_idempotent(self):
        args = ("record", "--results", self.hits({"company": "A", "website": "a.com"}))
        self.run_tool("find_state.py", *args, "--status", "skipped")
        self.assertEqual(self.seen()["leads"]["a.com"]["status"], "skipped")
        again = json.loads(self.run_tool("find_state.py", *args).stdout)
        self.assertEqual(again["added"], [])

    def test_record_does_not_record_pipeline_or_dnc(self):
        self.write_pipeline({"company": "N", "key": "n.com", "status": "do_not_contact"})
        self.run_tool("find_state.py", "record", "--results", self.hits({"company": "N", "website": "n.com"}))
        self.assertFalse((self.root / "prospects" / "seen_leads.json").exists())

    def test_record_rejects_bad_status(self):
        r = self.run_tool("find_state.py", "record", "--results", self.hits({"company": "A"}), "--status", "bogus")
        self.assertNotEqual(r.returncode, 0)

    def test_corrupt_seen_file_fails_without_overwriting(self):
        path = self.write("prospects/seen_leads.json", "{broken")
        r = self.run_tool("find_state.py", "record", "--results", self.hits({"company": "A"}))
        self.assertEqual(r.returncode, 1)
        self.assertEqual(path.read_text(encoding="utf-8"), "{broken")

    def test_dnc_matches_by_company_slug(self):
        self.write_pipeline({"company": "Acme Inc.", "key": "acme.com", "status": "do_not_contact"})
        out = self.candidates({"company": "ACME Inc", "website": "https://acme.io"}, {"company": "Fresh"})
        self.assertEqual([h["key"] for h in out["skipped_dnc"]], ["acme.io"])
        self.assertEqual([h["key"] for h in out["selected"]], ["name:fresh"])
        r = self.run_tool("find_state.py", "record", "--results",
                          self.hits({"company": "ACME Inc", "website": "https://acme.io"}))
        self.assertEqual(json.loads(r.stdout)["added"], [])

    def test_record_honors_valid_per_hit_status(self):
        r = self.run_tool("find_state.py", "record", "--results", self.hits(
            {"company": "A", "website": "a.com", "status": "unreachable"},
            {"company": "B", "website": "b.com", "status": "bogus"},
            {"company": "C", "website": "c.com"},
        ), "--status", "skipped")
        self.assertEqual(r.returncode, 0, r.stderr)
        leads = self.seen()["leads"]
        self.assertEqual([leads[k]["status"] for k in ("a.com", "b.com", "c.com")], ["unreachable", "skipped", "skipped"])

    def test_limit_applies_identically_to_candidates_and_record(self):
        hits = self.hits({"company": "A", "website": "a.com"}, {"company": "A", "website": "a.com"},
                         {"company": "B", "website": "b.com"}, {"company": "C", "website": "c.com"})
        r = self.run_tool("find_state.py", "candidates", "--results", hits, "--limit", "2")
        picked = [h["key"] for h in json.loads(r.stdout)["selected"]]
        self.assertEqual(picked, ["a.com", "b.com"])
        r = self.run_tool("find_state.py", "record", "--results", hits, "--limit", "2")
        self.assertEqual(json.loads(r.stdout)["added"], picked)
        self.assertEqual(sorted(self.seen()["leads"]), picked)

    def test_limit_zero_selects_nothing(self):
        r = self.run_tool("find_state.py", "candidates", "--results", self.hits({"company": "A"}), "--limit", "0")
        self.assertEqual(json.loads(r.stdout)["selected"], [])

    def test_utf8_output(self):
        out = self.candidates({"company": "Café Été", "website": "cafe.fr", "signal": "✓ levée"})
        self.assertEqual(out["selected"][0]["signal"], "✓ levée")


if __name__ == "__main__":
    unittest.main()
