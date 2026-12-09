#!/usr/bin/env python3
"""Keep /find's growing history out of the agent context.

  python3 tools/find_state.py candidates --results FILE [--limit N]
  python3 tools/find_state.py record --results FILE [--status new] [--limit N]

`candidates` takes a JSON array of search hits (company, website, source,
source_url, query, country, industry, size, signal, contact, notes) and prints
{selected, skipped_seen, skipped_pipeline, skipped_dnc, invalid}. Each selected
hit carries its `key`. Keys already in pipeline.csv, and any hit whose key or
company name slug matches a do_not_contact row, are never selected. --limit N
keeps the first N selected hits, in the same order for both commands. `record`
merges the selected hits into prospects/seen_leads.json (atomic write, existing
entries untouched); a hit's own valid `status` wins over --status.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

from lead_key import dnc_keys_and_slugs, force_utf8_output, is_dnc, load_seen, make_key, pipeline_keys, save_json, seen_path

STATUSES = ("new", "ranked", "skipped", "unreachable", "disqualified", "pitched")
_SOURCE = re.compile(r"^(websearch|manual|cli:[\w.-]+)$")
_TEXT_FIELDS = ("country", "industry", "size", "signal", "notes", "query", "source_url")


def read_hits(path: Path) -> list:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read {path}: {exc}") from exc
    if isinstance(data, dict):
        data = data.get("results")
    if not isinstance(data, list):
        raise ValueError("results must be a JSON array of leads")
    return data


def split(hits: list, limit=None) -> dict:
    _, seen = load_seen()
    in_pipeline, _ = pipeline_keys()
    dnc = dnc_keys_and_slugs()
    out = {"selected": [], "skipped_seen": [], "skipped_pipeline": [], "skipped_dnc": [], "invalid": []}
    batch = set()
    for index, hit in enumerate(hits):
        try:
            if not isinstance(hit, dict):
                raise ValueError("lead is not an object")
            for field in ("company", "website", "source"):
                if hit.get(field) is not None and not isinstance(hit[field], str):
                    raise ValueError(f"{field} must be a string")
            if hit.get("source") and not _SOURCE.match(hit["source"]):
                raise ValueError(f"invalid source: {hit['source']}")
            key = make_key(hit.get("company") or "", hit.get("website") or "")
        except ValueError as exc:
            out["invalid"].append({"index": index, "error": str(exc)})
            continue
        ref = {"key": key, "company": hit.get("company") or ""}
        if is_dnc(key, hit.get("company") or "", dnc):
            out["skipped_dnc"].append(ref)
        elif key in in_pipeline:
            out["skipped_pipeline"].append(ref)
        elif key in seen or key in batch:
            out["skipped_seen"].append(ref)
        else:
            batch.add(key)
            out["selected"].append({**hit, "key": key})
    if limit is not None:
        out["selected"] = out["selected"][: max(limit, 0)]
    return out


def entry_for(hit: dict, status: str) -> dict:
    contact = hit.get("contact") if isinstance(hit.get("contact"), dict) else {}
    entry = {
        "company": hit.get("company") or hit["key"],
        "website": hit.get("website") or "",
        "source": hit.get("source") or "websearch",
    }
    for field in _TEXT_FIELDS:
        entry[field] = str(hit.get(field) or "")
    entry["first_seen"] = date.today().isoformat()
    entry["contact"] = {f: str(contact.get(f) or "") for f in ("name", "role", "profile_url")}
    if hit.get("status") in STATUSES:
        status = hit["status"]
    entry.update({"status": status, "fit": None, "score": None, "ranked_at": None})
    return entry


def main() -> int:
    force_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("candidates", "record"))
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--status", default="new", choices=STATUSES)
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()
    try:
        result = split(read_hits(args.results), args.limit)
        if args.command == "candidates":
            print(json.dumps(result, ensure_ascii=False))
            return 0
        doc, leads = load_seen()
        added = []
        for hit in result["selected"]:
            leads[hit["key"]] = entry_for(hit, args.status)
            added.append(hit["key"])
        if added:
            save_json(seen_path(), doc)
        counts = {k: v for k, v in result.items() if k != "selected"}
        print(json.dumps({"added": added, **counts}, ensure_ascii=False))
        return 0
    except ValueError as exc:
        print(f"find_state: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
