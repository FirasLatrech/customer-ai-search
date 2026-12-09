#!/usr/bin/env python3
"""Export pipeline companies and deals to a local HubSpot import CSV.

  python3 tools/export_hubspot.py --pipeline "Sales Pipeline" --stage-map stages.json
  python3 tools/export_hubspot.py --pipeline "Sales Pipeline" --stage-map stages.json --open

The stage map is a JSON object from pipeline status to an existing HubSpot
deal stage. Opted-out companies are always excluded. Nothing is uploaded.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import tempfile
from pathlib import Path

from lead_key import FINAL_STATUSES, domain_of, force_utf8_output, is_dnc, pipeline_path, read_pipeline, root, slugify

COLUMNS = ["Company name", "Company domain name", "Deal name", "Pipeline", "Deal stage", "Amount"]


def workspace_path(path: Path) -> Path:
    path = path.expanduser()
    return path if path.is_absolute() else root() / path


def load_stage_map(path: Path) -> dict:
    mapping = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(mapping, dict) or any(
        not status.strip() or not isinstance(stage, str) or not stage.strip()
        for status, stage in mapping.items()
    ):
        raise ValueError("stage map must be a JSON object of statuses to nonempty stage names")
    return {status: stage.strip() for status, stage in mapping.items()}


def export_rows(rows: list, pipeline: str, stages: dict, open_only: bool = False) -> tuple[list, int]:
    blocked = [row for row in rows if row.get("status") == "do_not_contact"]
    dnc = (
        {row["key"] for row in blocked if row.get("key")},
        {slugify(row.get("company", "")) for row in blocked} - {""},
    )
    exported = []
    skipped = 0
    for number, row in enumerate(rows, 1):
        status = row.get("status", "")
        if status == "do_not_contact" or is_dnc(row.get("key", ""), row.get("company", ""), dnc):
            skipped += 1
            continue
        if open_only and status in FINAL_STATUSES:
            skipped += 1
            continue
        if status not in stages:
            raise ValueError(f"pipeline row {number} has no stage mapping for status {status!r}")
        domain = domain_of(row.get("website", ""))
        company = row.get("company", "") or domain
        if not company:
            raise ValueError(f"pipeline row {number} has no company name or usable website")
        amount = row.get("deal_value", "")
        if amount and not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", amount):
            raise ValueError(f"pipeline row {number} amount must be a nonnegative decimal or blank")
        exported.append({
            "Company name": company,
            "Company domain name": domain,
            "Deal name": f"{company} ({row.get('date') or 'undated'}, row {number})",
            "Pipeline": pipeline,
            "Deal stage": stages[status],
            "Amount": amount,
        })
    return exported, skipped


def write_csv_atomic(path: Path, rows: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".hubspot.", suffix=".tmp")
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
    parser.add_argument("--pipeline", required=True, help="Existing HubSpot deal pipeline name or internal value")
    parser.add_argument("--stage-map", type=Path, required=True, help="JSON file mapping local statuses to HubSpot deal stages")
    parser.add_argument("--out", type=Path, default=Path("reports/hubspot.csv"))
    parser.add_argument("--open", action="store_true", help="Exclude won, lost and no_response rows as well as opt-outs")
    args = parser.parse_args()
    if not args.pipeline.strip():
        parser.error("--pipeline must not be blank")
    out = workspace_path(args.out)
    stage_path = workspace_path(args.stage_map)
    try:
        if out.resolve() in {pipeline_path().resolve(), stage_path.resolve()}:
            raise ValueError("output must not overwrite pipeline.csv or the stage map")
        stages = load_stage_map(stage_path)
        rows, skipped = export_rows(read_pipeline(), args.pipeline.strip(), stages, args.open)
        write_csv_atomic(out, rows)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"export_hubspot: {exc}", file=sys.stderr)
        return 1
    print(out)
    print(f"Exported {len(rows)} deal row(s); skipped {skipped} row(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
