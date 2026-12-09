import csv
import io
from unittest.mock import patch

from _cas import CasCase, HEADER

import export_hubspot


class HubSpotExportTests(CasCase):
    def setUp(self):
        super().setUp()
        self.write_json("stages.json", {
            "drafted": "Qualified to buy", "contacted": "Appointment scheduled",
            "won": "Closed won", "lost": "Closed lost", "no_response": "Closed lost",
        })

    def export(self, *args):
        return self.run_tool("export_hubspot.py", "--pipeline", "Sales Pipeline",
                             "--stage-map", "stages.json", *args)

    def output_rows(self, relative="reports/hubspot.csv"):
        with (self.root / relative).open(encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))

    def test_company_and_deal_csv_preserves_quoting_and_unicode(self):
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=HEADER.split(","), lineterminator="\n")
        writer.writeheader()
        writer.writerow({
            "company": 'Élan, "Example"', "website": "https://www.elan.example/about",
            "status": "drafted", "date": "2026-12-01", "deal_value": "1200.50",
            "contact_name": "Fictional Person", "notes": "Private draft notes",
        })
        source = self.write("pipeline.csv", buffer.getvalue())
        original = source.read_bytes()
        result = self.export()
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = self.output_rows()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["Company name"], 'Élan, "Example"')
        self.assertEqual(rows[0]["Company domain name"], "elan.example")
        self.assertEqual(rows[0]["Pipeline"], "Sales Pipeline")
        self.assertEqual(rows[0]["Deal stage"], "Qualified to buy")
        self.assertEqual(rows[0]["Amount"], "1200.50")
        self.assertTrue(rows[0]["Deal name"])
        self.assertEqual(list(rows[0]), export_hubspot.COLUMNS)
        self.assertEqual(source.read_bytes(), original)
        text = (self.root / "reports/hubspot.csv").read_text(encoding="utf-8")
        self.assertNotIn("Private draft notes", text)
        self.assertNotIn("Fictional Person", text)
        self.assertNotIn("Élan", result.stdout)

    def test_opt_out_blocks_every_row_by_key_or_company_slug(self):
        self.write_pipeline(
            {"company": "Example", "key": "example.test", "status": "won"},
            {"company": "Example", "key": "name:example", "status": "do_not_contact"},
            {"company": "Example!", "key": "other.test", "status": "drafted"},
            {"company": "Different label", "key": "name:example", "status": "drafted"},
            {"company": "Allowed", "key": "allowed.test", "status": "drafted"},
        )
        for args in ((), ("--open",)):
            with self.subTest(args=args):
                result = self.export(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual([r["Company name"] for r in self.output_rows()], ["Allowed"])
                self.assertIn("skipped 4 row(s)", result.stdout)

    def test_open_filter_retains_names_for_remaining_deals(self):
        self.write_pipeline(
            {"company": "Repeat", "status": "won"},
            {"company": "Repeat", "status": "drafted"},
            {"company": "Other", "status": "lost"},
            {"company": "No reply", "status": "no_response"},
        )
        self.assertEqual(self.export().returncode, 0)
        rows = self.output_rows()
        self.assertEqual(len({r["Deal name"] for r in rows}), 4)
        self.assertEqual(self.export("--open").returncode, 0)
        self.assertEqual(self.output_rows(), [rows[1]])

    def test_missing_pipeline_exports_header_only(self):
        result = self.export()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.output_rows(), [])
        self.assertFalse((self.root / "pipeline.csv").exists())
        self.assertIn("Exported 0 deal row(s)", result.stdout)

    def test_missing_stage_mapping_preserves_previous_export(self):
        self.write_pipeline({"company": "Example", "status": "meeting"})
        previous = self.write("reports/hubspot.csv", "previous export\n")
        result = self.export()
        self.assertEqual(result.returncode, 1)
        self.assertIn("no stage mapping", result.stderr)
        self.assertEqual(previous.read_text(encoding="utf-8"), "previous export\n")

    def test_invalid_stage_maps_fail_without_writing(self):
        for content in ('{', '[]', '{"drafted": 1}', '{"drafted": ""}'):
            with self.subTest(content=content):
                self.write("stages.json", content)
                result = self.export()
                self.assertEqual(result.returncode, 1)
                self.assertNotIn("Traceback", result.stderr)
                self.assertFalse((self.root / "reports/hubspot.csv").exists())

    def test_amounts_must_be_exact_decimals_or_blank(self):
        for value in ("-1", "NaN", "1000-2000", "€5k"):
            with self.subTest(value=value):
                self.write_pipeline({"company": "Example", "status": "drafted", "deal_value": value})
                result = self.export()
                self.assertEqual(result.returncode, 1)
                self.assertIn("nonnegative decimal", result.stderr)
                self.assertFalse((self.root / "reports/hubspot.csv").exists())
        self.write_pipeline(
            {"company": "Zero", "status": "drafted", "deal_value": "0"},
            {"company": "Blank", "status": "drafted"},
        )
        self.assertEqual(self.export().returncode, 0)
        self.assertEqual([r["Amount"] for r in self.output_rows()], ["0", ""])

    def test_output_cannot_overwrite_inputs(self):
        self.write_pipeline({"company": "Example", "status": "drafted"})
        for relative in ("pipeline.csv", "stages.json"):
            with self.subTest(relative=relative):
                original = (self.root / relative).read_bytes()
                result = self.export("--out", relative)
                self.assertEqual(result.returncode, 1)
                self.assertIn("must not overwrite", result.stderr)
                self.assertEqual((self.root / relative).read_bytes(), original)

    def test_name_only_and_domain_only_companies_and_relative_output(self):
        self.write_pipeline(
            {"company": "Name only", "status": "drafted"},
            {"website": "https://www.domain.example/about", "status": "drafted"},
        )
        result = self.export("--out", "exports/companies.csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = self.output_rows("exports/companies.csv")
        self.assertEqual(rows[0]["Company domain name"], "")
        self.assertEqual(rows[1]["Company name"], "domain.example")

    def test_atomic_replace_failure_keeps_old_export_and_removes_temp(self):
        previous = self.write("reports/hubspot.csv", "previous export\n")
        with patch.object(export_hubspot.os, "replace", side_effect=OSError("replace failed")):
            with self.assertRaises(OSError):
                export_hubspot.write_csv_atomic(previous, [])
        self.assertEqual(previous.read_text(encoding="utf-8"), "previous export\n")
        self.assertEqual(list(previous.parent.glob(".hubspot.*.tmp")), [])

    def test_blank_pipeline_is_a_usage_error(self):
        result = self.run_tool("export_hubspot.py", "--pipeline", " ",
                               "--stage-map", "stages.json")
        self.assertEqual(result.returncode, 2)
        self.assertIn("must not be blank", result.stderr)
