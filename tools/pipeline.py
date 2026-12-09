#!/usr/bin/env python3
"""Read and write pipeline.csv without hand-editing it.

  python3 tools/pipeline.py add (--row JSON | --row-file FILE) [--force]
  python3 tools/pipeline.py update --key K ([--status S] [--note TEXT] [--next-step TEXT] [--next-date YYYY-MM-DD] [--date YYYY-MM-DD] [--deal-value V] | --fields-file FILE)
  python3 tools/pipeline.py check --key K [--company NAME]
  python3 tools/pipeline.py list [--open]

add appends a row under the exact 16-column header (the file is created with
it when missing). Commas, quotes and newlines are stripped from every value.
It refuses when the key already has an open row, or when the key or the
company name slug matches a do_not_contact row. --force overrides an open row,
never a do_not_contact one. --row-file
reads the same JSON object from a file. update touches only the columns given,
on the latest row for the key, and appends "<note> <today>" to notes.
--fields-file reads a JSON object with any of status, note, next_step,
next_date, date, deal_value; it cannot be mixed with the flags. update refuses
a status change on a do_not_contact row (notes still go through). check
matches rows by key or by company name (casefolded, or same slug) and prints
{exists, status, do_not_contact, date, notes, matched_by}, where matched_by is
"key", "company" or null and status, date and notes come from the latest
matching row. list prints the rows as JSON.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import tempfile
from datetime import date
from pathlib import Path

from lead_key import FINAL_STATUSES, PIPELINE_COLUMNS, force_utf8_output, make_key, pipeline_path, read_pipeline, slugify

STATUSES = ("drafted", "contacted", "replied", "meeting", "proposal", "won", "lost", "no_response", "not_now", "do_not_contact")
CHANNELS = ("email", "linkedin", "phone", "referral", "other")
_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def clean(value) -> str:
    text = re.sub(r"[\r\n]+", " ", str(value if value is not None else ""))
    return re.sub(r"\s+", " ", text.replace(",", "").replace('"', "").replace("'", "")).strip()


def load_raw() -> list:
    path = pipeline_path()
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return [{c: (row.get(c) or "") for c in PIPELINE_COLUMNS} for row in csv.DictReader(handle)]


def save_raw(rows: list) -> None:
    path = pipeline_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".pipeline.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=PIPELINE_COLUMNS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def is_open(row: dict) -> bool:
    return row.get("status") not in FINAL_STATUSES


def _read_object(path, flag: str) -> dict:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read {flag} {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{flag} must hold a JSON object")
    return data


def cmd_add(args) -> int:
    if args.row_file is not None:
        row = _read_object(args.row_file, "--row-file")
    else:
        try:
            row = json.loads(args.row)
        except json.JSONDecodeError as exc:
            raise ValueError(f"--row is not valid JSON: {exc}") from exc
        if not isinstance(row, dict):
            raise ValueError("--row must be a JSON object")
    extra = sorted(set(row) - set(PIPELINE_COLUMNS))
    if extra:
        raise ValueError(f"unknown columns: {', '.join(extra)}")
    out = {c: clean(row.get(c)) for c in PIPELINE_COLUMNS}
    out["date"] = out["date"] or date.today().isoformat()
    if not out["key"]:
        out["key"] = make_key(out["company"], out["website"])
    if not out["company"]:
        raise ValueError("row needs a company")
    if out["status"] not in STATUSES:
        raise ValueError(f"status must be one of: {', '.join(STATUSES)}")
    if out["channel"] and out["channel"] not in CHANNELS:
        raise ValueError(f"channel must be one of: {', '.join(CHANNELS)}")
    for column in ("date", "next_date"):
        if out[column] and not _DATE.match(out[column]):
            raise ValueError(f"{column} must be YYYY-MM-DD")
    rows = load_raw()
    slug = slugify(out["company"])
    blocking = [
        r for r in rows
        if (r["key"] == out["key"] and (is_open(r) or r["status"] == "do_not_contact"))
        or (r["status"] == "do_not_contact" and slug and slugify(r["company"]) == slug)
    ]
    dnc = [r for r in blocking if r["status"] == "do_not_contact"]
    if dnc and out["status"] != "do_not_contact":
        raise ValueError(f"{out['key']} matches a do_not_contact row ({dnc[-1]['company']}); opt-outs are permanent and --force does not override them")
    if blocking and not dnc and not args.force and out["status"] != "do_not_contact":
        raise ValueError(f"{out['key']} already has a {blocking[-1]['status']} row; use --force to add anyway")
    flipped = []
    if out["status"] == "do_not_contact":
        # An opt-out is company-wide: close every open row for the same key or company.
        for r in rows:
            same = r["key"] == out["key"] or (slug and slugify(r["company"]) == slug)
            if same and is_open(r) and r["status"] != "do_not_contact":
                r["status"] = "do_not_contact"
                note = f"opt-out recorded under {out['key']} {date.today().isoformat()}"
                r["notes"] = f"{r['notes']} - {note}" if r["notes"] else note
                flipped.append(r["key"])
    save_raw(rows + [out])
    result = {"added": out["key"], "status": out["status"]}
    if flipped:
        result["also_flipped"] = flipped
    print(json.dumps(result))
    return 0


def cmd_prune(args) -> int:
    rows = load_raw()
    kept = [r for r in rows if r["status"] == "do_not_contact"]
    save_raw(kept)
    print(json.dumps({"kept_do_not_contact": len(kept), "removed": len(rows) - len(kept)}))
    return 0


UPDATE_FIELDS = ("status", "note", "next_step", "next_date", "date", "deal_value")


def cmd_update(args) -> int:
    flags = {f: getattr(args, f) for f in UPDATE_FIELDS}
    if args.fields_file is not None:
        if any(v is not None for v in flags.values()):
            raise ValueError("use either --fields-file or the field flags, not both")
        data = _read_object(args.fields_file, "--fields-file")
        extra = sorted(set(data) - set(UPDATE_FIELDS))
        if extra:
            raise ValueError(f"unknown fields: {', '.join(extra)}")
        for name, value in data.items():
            if value is not None and (isinstance(value, (dict, list, bool)) or not isinstance(value, (str, int, float))):
                raise ValueError(f"{name} must be a string or number")
        flags = {f: (None if data.get(f) is None else str(data[f])) for f in UPDATE_FIELDS}
    if all(v is None for v in flags.values()):
        raise ValueError("nothing to update")
    if flags["date"] and not _DATE.match(flags["date"]):
        raise ValueError("date must be YYYY-MM-DD")
    if flags["status"] is not None and flags["status"] not in STATUSES:
        raise ValueError(f"status must be one of: {', '.join(STATUSES)}")
    if flags["next_date"] and not _DATE.match(flags["next_date"]):
        raise ValueError("next_date must be YYYY-MM-DD")
    rows = load_raw()
    matches = [r for r in rows if r["key"] == args.key]
    if not matches:
        raise ValueError(f"no pipeline row for {args.key}")
    row = matches[-1]
    if flags["status"] is not None and row["status"] == "do_not_contact" and flags["status"] != "do_not_contact":
        raise ValueError(f"{args.key} is do_not_contact; its status cannot be changed (notes can still be added)")
    if flags["status"] is not None:
        row["status"] = flags["status"]
    if flags["next_step"] is not None:
        row["next_step"] = clean(flags["next_step"])
    if flags["next_date"] is not None:
        row["next_date"] = clean(flags["next_date"])
    if flags["date"] is not None:
        row["date"] = clean(flags["date"])
    if flags["deal_value"] is not None:
        row["deal_value"] = clean(flags["deal_value"])
    if flags["note"]:
        note = f"{clean(flags['note'])} {date.today().isoformat()}"
        row["notes"] = f"{row['notes']} - {note}" if row["notes"] else note
    save_raw(rows)
    print(json.dumps({"updated": args.key, "status": row["status"]}))
    return 0


def cmd_check(args) -> int:
    rows = read_pipeline()
    name = clean(args.company).casefold()
    slug = slugify(args.company)
    by_key = [r for r in rows if r["key"] == args.key]
    by_company = [r for r in rows if r not in by_key and (
        (name and clean(r.get("company", "")).casefold() == name) or (slug and slugify(r.get("company", "")) == slug))]
    found = [r for r in rows if r in by_key or r in by_company]
    last = found[-1] if found else None
    print(json.dumps({
        "exists": bool(found),
        "status": last["status"] if last else None,
        "do_not_contact": any(r["status"] == "do_not_contact" for r in found),
        "date": last.get("date") if last else None,
        "notes": last.get("notes") if last else None,
        "matched_by": "key" if by_key else "company" if by_company else None,
    }, ensure_ascii=False))
    return 0


def cmd_list(args) -> int:
    rows = read_pipeline()
    print(json.dumps([r for r in rows if is_open(r)] if args.open else rows, ensure_ascii=False))
    return 0


def main() -> int:
    force_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add")
    source = add.add_mutually_exclusive_group(required=True)
    source.add_argument("--row")
    source.add_argument("--row-file")
    add.add_argument("--force", action="store_true")
    upd = sub.add_parser("update")
    upd.add_argument("--key", required=True)
    for name in ("status", "note", "next-step", "next-date", "date", "deal-value"):
        upd.add_argument("--" + name)
    upd.add_argument("--fields-file")
    chk = sub.add_parser("check")
    chk.add_argument("--key", required=True)
    chk.add_argument("--company", default="")
    prn = sub.add_parser("prune")
    prn.add_argument("--keep-dnc", action="store_true", required=True)
    lst = sub.add_parser("list")
    lst.add_argument("--open", action="store_true")
    args = parser.parse_args()
    try:
        return {"add": cmd_add, "update": cmd_update, "check": cmd_check, "list": cmd_list, "prune": cmd_prune}[args.command](args)
    except (ValueError, OSError) as exc:
        print(f"pipeline: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
