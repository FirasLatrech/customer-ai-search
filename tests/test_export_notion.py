import csv
import io
from unittest.mock import patch

from _cas import CasCase, HEADER

import export_notion


class NotionExportTests(CasCase):
    def export(self, *args):
        return self.run_tool("export_notion.py", *args)

    def output_rows(self, relative="reports/notion.csv"):
        with (self.root / relative).open(encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))

    def test_import_columns_quoting_unicode_and_dates(self):
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=HEADER.split(","), lineterminator="\n")
        writer.writeheader()
        writer.writerow({
            "company": 'Élan, "Example"', "website": "https://elan.example",
            "status": "meeting", "fit": "high", "score": "8", "deal_value": "€5k",
            "date": "2026-12-12", "next_date": "2028-02-29",
            "next_step": "Review\nproposal, then reply", "source": "Referral",
            "contact_name": "Private contact", "notes": "Private notes",
            "outreach_dir": "outreach/private",
        })
        source = self.write("pipeline.csv", buffer.getvalue())
        original = source.read_bytes()
        result = self.export()
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = self.output_rows()
        self.assertEqual(len(rows), 1)
        self.assertEqual(list(rows[0]), export_notion.COLUMNS)
        self.assertEqual(list(rows[0])[0], "Name")
        self.assertEqual(rows[0]["Name"], 'Élan, "Example"')
        self.assertEqual(rows[0]["Lead key"], "elan.example")
        self.assertEqual(rows[0]["Date"], "12/12/2026")
        self.assertEqual(rows[0]["Next date"], "02/29/2028")
        self.assertEqual(rows[0]["Deal value"], "€5k")
        self.assertEqual(rows[0]["Score"], "8")
        self.assertEqual(rows[0]["Next step"].splitlines(), ["Review", "proposal, then reply"])
        text = (self.root / "reports/notion.csv").read_text(encoding="utf-8")
        self.assertNotIn("Private", text)
        self.assertNotIn("outreach/private", text)
        self.assertNotIn("Élan", result.stdout)
        self.assertEqual(source.read_bytes(), original)

    def test_opt_out_blocks_every_matching_key_and_company_slug(self):
        self.write_pipeline(
            {"company": "Blocked", "key": "old.example", "status": "won", "date": "bad"},
            {"company": "Blocked", "key": "new.example", "status": "do_not_contact"},
            {"company": "Blocked!", "key": "other.example", "status": "drafted"},
            {"company": "Different name", "key": "new.example", "status": "drafted"},
            {"company": "Allowed", "status": "drafted"},
        )
        for args in ((), ("--open",)):
            with self.subTest(args=args):
                result = self.export(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual([r["Name"] for r in self.output_rows()], ["Allowed"])
                self.assertIn("skipped 4 row(s)", result.stdout)

    def test_open_filter_excludes_closed_rows(self):
        self.write_pipeline(*(
            {"company": status, "status": status}
            for status in ("won", "lost", "no_response", "drafted", "not_now")
        ))
        self.assertEqual(self.export().returncode, 0)
        self.assertEqual(len(self.output_rows()), 5)
        self.assertEqual(self.export("--open").returncode, 0)
        self.assertEqual([r["Name"] for r in self.output_rows()], ["drafted", "not_now"])

    def test_missing_pipeline_exports_header_without_creating_state(self):
        result = self.export()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.output_rows(), [])
        self.assertFalse((self.root / "pipeline.csv").exists())
        self.assertIn("Exported 0 row(s)", result.stdout)

    def test_invalid_dates_preserve_previous_export(self):
        previous = self.write("reports/notion.csv", "previous export\n")
        for field in ("date", "next_date"):
            for value in ("2026-02-30", "20261212", "12/12/2026", "2026-12-12T12:00:00"):
                with self.subTest(field=field, value=value):
                    self.write_pipeline({"company": "Example", "status": "drafted", field: value})
                    result = self.export()
                    self.assertEqual(result.returncode, 1)
                    self.assertIn(field, result.stderr)
                    self.assertNotIn("Traceback", result.stderr)
                    self.assertEqual(previous.read_text(encoding="utf-8"), "previous export\n")

    def test_relative_output_and_domain_only_title(self):
        self.write_pipeline({"website": "https://www.example.test/about", "status": "drafted"})
        result = self.export("--out", "exports/pipeline.csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        row = self.output_rows("exports/pipeline.csv")[0]
        self.assertEqual(row["Name"], "example.test")
        self.assertEqual(row["Date"], "")
        self.assertEqual(row["Next date"], "")

    def test_output_cannot_overwrite_source_pipeline(self):
        source = self.write_pipeline({"company": "Example", "status": "drafted"})
        original = source.read_bytes()
        result = self.export("--out", "reports/../pipeline.csv")
        self.assertEqual(result.returncode, 1)
        self.assertIn("must not overwrite", result.stderr)
        self.assertEqual(source.read_bytes(), original)

    def test_atomic_failure_preserves_previous_export(self):
        previous = self.write("reports/notion.csv", "previous export\n")
        with patch.object(export_notion.os, "replace", side_effect=OSError("replace failed")):
            with self.assertRaises(OSError):
                export_notion.write_csv_atomic(previous, [])
        self.assertEqual(previous.read_text(encoding="utf-8"), "previous export\n")
        self.assertEqual(list(previous.parent.glob(".notion.*.tmp")), [])

    def test_missing_company_and_website_is_rejected(self):
        self.write_pipeline({"status": "drafted"})
        result = self.export()
        self.assertEqual(result.returncode, 1)
        self.assertIn("no company name or usable website", result.stderr)
        self.assertFalse((self.root / "reports/notion.csv").exists())
