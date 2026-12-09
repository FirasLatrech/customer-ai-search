import json
import unittest
from datetime import date

from _cas import CasCase


def lead(company, **kw):
    base = {"company": company, "website": "https://" + company.lower() + ".com", "status": "new",
            "first_seen": "2026-12-01", "fit": None, "score": None, "ranked_at": None, "notes": ""}
    base.update(kw)
    return base


class Candidates(CasCase):
    def cands(self, *args):
        r = self.run_tool("rank_state.py", "candidates", *args)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_missing_files_are_empty(self):
        out = self.cands()
        self.assertEqual((out["eligible"], out["deferred"], out["excluded_by_pipeline"], out["leads"]), (0, 0, 0, []))

    def test_only_new_by_default_and_all_adds_ranked(self):
        self.write_seen({
            "a.com": lead("A"), "b.com": lead("B", status="ranked", score=60, fit="medium"),
            "c.com": lead("C", status="skipped"), "d.com": lead("D", status="pitched"),
        })
        self.assertEqual([x["key"] for x in self.cands()["leads"]], ["a.com"])
        self.assertEqual(sorted(x["key"] for x in self.cands("--all")["leads"]), ["a.com", "b.com", "c.com"])

    def test_unreachable_is_eligible_by_default(self):
        self.write_seen({"a.com": lead("A", status="unreachable"), "b.com": lead("B", status="ranked")})
        self.assertEqual([x["key"] for x in self.cands()["leads"]], ["a.com"])
        self.assertEqual(sorted(x["key"] for x in self.cands("--all")["leads"]), ["a.com", "b.com"])

    def test_state_file_exists_flag(self):
        self.assertIs(self.cands()["state_file_exists"], False)
        self.write_seen({})
        self.assertIs(self.cands()["state_file_exists"], True)

    def test_dnc_company_slug_excludes_lead_with_other_key(self):
        self.write_seen({"other.com": lead("Acme Inc"), "f.com": lead("F")})
        self.write_pipeline({"company": "ACME Inc.", "key": "acme.com", "status": "do_not_contact"})
        out = self.cands()
        self.assertEqual([x["key"] for x in out["leads"]], ["f.com"])
        self.assertEqual(out["excluded_by_pipeline"], 1)

    def test_limit_and_deferred_oldest_first(self):
        self.write_seen({f"k{i}.com": lead(f"K{i}", first_seen=f"2026-12-0{i}") for i in range(1, 6)})
        out = self.cands("--limit", "2")
        self.assertEqual([x["key"] for x in out["leads"]], ["k1.com", "k2.com"])
        self.assertEqual((out["eligible"], out["deferred"]), (5, 3))

    def test_pipeline_and_dnc_are_excluded(self):
        self.write_seen({"a.com": lead("A"), "p.com": lead("P"), "n.com": lead("N"), "f.com": lead("F")})
        self.write_pipeline(
            {"company": "P", "key": "p.com", "status": "drafted"},
            {"company": "N", "key": "n.com", "status": "do_not_contact"},
        )
        out = self.cands()
        self.assertEqual(sorted(x["key"] for x in out["leads"]), ["a.com", "f.com"])
        self.assertEqual(out["excluded_by_pipeline"], 2)

    def test_focus_filters(self):
        self.write_seen({
            "a.com": lead("A", industry="Fintech"), "b.com": lead("B", signal="raised funding"), "c.com": lead("C", industry="Retail"),
        })
        out = self.cands("--focus", "FINTECH")
        self.assertEqual([x["key"] for x in out["leads"]], ["a.com"])
        self.assertEqual(out["eligible"], 1)

    def test_focus_matches_exact_key_with_all_and_limit(self):
        self.write_seen({"acme.com": lead("Acme", status="pitched"), "acme.co": lead("Other", status="ranked", score=50, fit="medium")})
        out = self.cands("--focus", "ACME.COM", "--all", "--limit", "1")
        # pitched is outside --all's new/ranked set, so only the ranked lead can match by text
        self.assertEqual([x["key"] for x in out["leads"]], [])
        self.write_seen({"acme.com": lead("Acme", status="ranked", score=50, fit="medium"), "x.com": lead("Acmeish")})
        out = self.cands("--focus", "acme.com", "--all", "--limit", "1")
        self.assertEqual([x["key"] for x in out["leads"]], ["acme.com"])
        self.assertEqual(out["leads"][0]["company"], "Acme")

    def test_compact_fields(self):
        self.write_seen({"a.com": lead("A", signal="x" * 500, contact={"name": "Jo"})})
        item = self.cands()["leads"][0]
        self.assertEqual(len(item["signal"]), 300)
        self.assertEqual(item["contact"], {"name": "Jo"})
        self.assertNotIn("first_seen", item)


class Show(CasCase):
    def show(self, key):
        r = self.run_tool("rank_state.py", "show", "--key", key)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_found_returns_full_entry_with_key(self):
        self.write_seen({"a.com": lead("A", status="ranked", score=80, fit="high", ranked_at="2026-12-02",
                                       contact={"name": "Ann"}, notes="n")})
        out = self.show("a.com")
        self.assertTrue(out["found"])
        got = out["lead"]
        self.assertEqual((got["key"], got["status"], got["fit"], got["score"], got["ranked_at"], got["notes"]),
                         ("a.com", "ranked", "high", 80, "2026-12-02", "n"))
        self.assertEqual(got["contact"], {"name": "Ann"})

    def test_not_found_and_exact_key_only(self):
        self.write_seen({"a.com": lead("A")})
        self.assertEqual(self.show("A.com"), {"found": False})
        self.assertEqual(self.show("a.co"), {"found": False})

    def test_missing_file_and_pipeline_exclusion_ignored(self):
        self.assertEqual(self.show("a.com"), {"found": False})
        self.write_seen({"a.com": lead("A")})
        self.write_pipeline({"company": "A", "key": "a.com", "status": "do_not_contact"})
        self.assertTrue(self.show("a.com")["found"])


class Apply(CasCase):
    def apply(self, rows):
        path = self.write_json("scores.json", rows)
        r = self.run_tool("rank_state.py", "apply", "--scores", str(path))
        return r, json.loads(r.stdout)

    def test_writes_back_score_fit_status_notes(self):
        self.write_seen({"a.com": lead("A"), "b.com": lead("B"), "c.com": lead("C")})
        r, out = self.apply([
            {"key": "a.com", "score": 82, "notes": "strong"},
            {"key": "b.com", "score": 69.6},
            {"key": "c.com", "score": 10, "status": "disqualified", "notes": "geo gate FAIL"},
        ])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(out["updated"], ["a.com", "b.com", "c.com"])
        leads = self.seen()["leads"]
        self.assertEqual((leads["a.com"]["fit"], leads["a.com"]["score"], leads["a.com"]["status"]), ("high", 82, "ranked"))
        self.assertEqual(leads["a.com"]["ranked_at"], date.today().isoformat())
        self.assertEqual(leads["a.com"]["notes"], "strong")
        self.assertEqual((leads["b.com"]["fit"], leads["b.com"]["score"]), ("high", 70))
        self.assertEqual((leads["c.com"]["status"], leads["c.com"]["fit"]), ("disqualified", None))
        self.assertEqual(leads["c.com"]["score"], 10)

    def test_band_edges(self):
        self.write_seen({k: lead(k[0]) for k in ("a.com", "b.com", "c.com", "d.com")})
        self.apply([{"key": "a.com", "score": 70}, {"key": "b.com", "score": 69}, {"key": "c.com", "score": 50}, {"key": "d.com", "score": 49}])
        fits = {k: v["fit"] for k, v in self.seen()["leads"].items()}
        self.assertEqual(fits, {"a.com": "high", "b.com": "medium", "c.com": "medium", "d.com": "low"})

    def test_weighted_subscores(self):
        self.write_seen({"a.com": lead("A")})
        self.apply([{"key": "a.com", "scores": {"icp_fit": 100, "need": 80, "timing": 50, "reachability": 0, "value": 100}}])
        self.assertEqual(self.seen()["leads"]["a.com"]["score"], 74)  # 30+24+10+0+10

    def test_keeps_existing_notes_when_none_given(self):
        self.write_seen({"a.com": lead("A", notes="kept")})
        self.apply([{"key": "a.com", "score": 55}])
        self.assertEqual(self.seen()["leads"]["a.com"]["notes"], "kept")

    def test_status_only_and_fit_only_without_score(self):
        self.write_seen({"a.com": lead("A", score=60, fit="medium", status="ranked", ranked_at="2026-01-01"), "b.com": lead("B")})
        r, out = self.apply([{"key": "a.com", "status": "pitched"}, {"key": "b.com", "status": "unreachable", "fit": "low"}])
        self.assertEqual(r.returncode, 0)
        leads = self.seen()["leads"]
        self.assertEqual((leads["a.com"]["status"], leads["a.com"]["score"], leads["a.com"]["ranked_at"]), ("pitched", 60, "2026-01-01"))
        self.assertEqual((leads["b.com"]["status"], leads["b.com"]["fit"], leads["b.com"]["score"], leads["b.com"]["ranked_at"]), ("unreachable", "low", None, None))

    def test_explicit_fit_wins_and_ranked_at_for_disqualified(self):
        self.write_seen({"a.com": lead("A")})
        self.apply([{"key": "a.com", "status": "disqualified", "fit": "low", "score": 90}])
        entry = self.seen()["leads"]["a.com"]
        self.assertEqual((entry["fit"], entry["score"], entry["ranked_at"]), (None, 90, date.today().isoformat()))

    def test_unknown_keys_are_reported_not_fatal(self):
        self.write_seen({"a.com": lead("A")})
        r, out = self.apply([{"key": "a.com", "score": 90}, {"key": "ghost.com", "score": 50}])
        self.assertEqual(r.returncode, 0)
        self.assertEqual((out["updated"], out["unknown_keys"], out["invalid"]), (["a.com"], ["ghost.com"], []))

    def test_invalid_rows_reported_valid_ones_applied(self):
        self.write_seen({"a.com": lead("A")})
        r, out = self.apply([
            {"key": "a.com", "score": 90}, {"key": "a.com", "score": 101}, {"key": "a.com", "status": "bogus"},
            {"key": "a.com", "fit": "great"}, {"key": "a.com", "notes": 5}, "junk",
        ])
        self.assertEqual(r.returncode, 1)
        self.assertEqual(out["updated"], ["a.com"])
        self.assertEqual(len(out["invalid"]), 5)
        self.assertEqual(self.seen()["leads"]["a.com"]["score"], 90)

    def test_bad_file(self):
        r = self.run_tool("rank_state.py", "apply", "--scores", str(self.root / "none.json"))
        self.assertEqual(r.returncode, 1)


class Shortlist(CasCase):
    def test_top_ranked_not_in_pipeline(self):
        self.write_seen({
            "a.com": lead("A", status="ranked", fit="high", score=90, notes="gates ok"),
            "b.com": lead("B", status="ranked", fit="medium", score=60),
            "c.com": lead("C", status="ranked", fit="low", score=30),
            "d.com": lead("D", status="ranked", fit="high", score=95),
            "e.com": lead("E", status="new"),
            "f.com": lead("F", status="ranked", fit="high", score=99),
        })
        self.write_pipeline({"company": "F", "key": "f.com", "status": "do_not_contact"})
        r = self.run_tool("rank_state.py", "shortlist", "--top", "2")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual([x["key"] for x in out["shortlist"]], ["d.com", "a.com"])
        self.assertEqual(out["ranked_eligible"], 3)
        self.assertEqual(out["shortlist"][1]["notes"], "gates ok")

    def test_empty(self):
        out = json.loads(self.run_tool("rank_state.py", "shortlist").stdout)
        self.assertEqual(out, {"shortlist": [], "ranked_eligible": 0})

    def test_shortlist_excludes_dnc_by_company_slug(self):
        self.write_seen({
            "acme.com": {"company": "Acme", "status": "ranked", "fit": "high", "score": 90},
            "b.com": {"company": "B", "status": "ranked", "fit": "high", "score": 80},
        })
        self.write_pipeline({"company": "ACME", "key": "name:acme", "status": "do_not_contact"})
        out = json.loads(self.run_tool("rank_state.py", "shortlist").stdout)
        self.assertEqual([x["key"] for x in out["shortlist"]], ["b.com"])


if __name__ == "__main__":
    unittest.main()
