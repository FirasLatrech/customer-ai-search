#!/usr/bin/env python3
"""Export the pipeline to a local CSV for Notion database import.

  python3 tools/export_notion.py [--out reports/notion.csv] [--open]

Opted-out companies are always excluded. Dates are exported as MM/DD/YYYY.
Nothing is uploaded, and the source pipeline is never changed.
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import sys
import tempfile
from datetime import date
from pathlib import Path

from lead_key import domain_of, exportable_pipeline_rows, force_utf8_output, pipeline_path, read_pipeline, root

COLUMNS = [
    "Name", "Lead key", "Website", "Status", "Fit", "Score", "Deal value",
    "Date", "Next step", "Next date", "Source",
]


def notion_date(value: str, number: int, field: str) -> str:
    if not value:
        return ""
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError(f"pipeline row {number} {field} must be YYYY-MM-DD or blank")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"pipeline row {number} {field} is not a valid date") from exc
    return f"{parsed.month:02d}/{parsed.day:02d}/{parsed.year:04d}"


def export_rows(rows: list, open_only: bool = False) -> tuple[list, int]:
    selected, skipped = exportable_pipeline_rows(rows, open_only)
    exported = []
    for number, row in selected:
        name = row.get("company", "") or domain_of(row.get("website", ""))
        if not name:
            raise ValueError(f"pipeline row {number} has no company name or usable website")
        exported.append({
            "Name": name,
            "Lead key": row.get("key", ""),
            "Website": row.get("website", ""),
            "Status": row.get("status", ""),
            "Fit": row.get("fit", ""),
            "Score": row.get("score", ""),
            "Deal value": row.get("deal_value", ""),
            "Date": notion_date(row.get("date", ""), number, "date"),
            "Next step": row.get("next_step", ""),
            "Next date": notion_date(row.get("next_date", ""), number, "next_date"),
            "Source": row.get("source", ""),
        })
    return exported, skipped


def write_csv_atomic(path: Path, rows: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".notion.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        os.replace(temporary, path)
    except BaseException:
        if os.path.exists(temporary):
            os.unlink(temporary)
        raise


def main() -> int:
    force_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=Path("reports/notion.csv"))
    parser.add_argument("--open", action="store_true", help="Export open rows only; opt-outs are always excluded")
    args = parser.parse_args()
    out = args.out.expanduser()
    out = out if out.is_absolute() else root() / out
    try:
        if out.resolve() == pipeline_path().resolve():
            raise ValueError("output must not overwrite pipeline.csv")
        rows, skipped = export_rows(read_pipeline(), args.open)
        write_csv_atomic(out, rows)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"export_notion: {exc}", file=sys.stderr)
        return 1
    print(out)
    print(f"Exported {len(rows)} row(s); skipped {skipped} row(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
