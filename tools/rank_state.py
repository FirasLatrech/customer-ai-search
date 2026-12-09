#!/usr/bin/env python3
"""Batch triage state for /rank. Never load seen_leads.json into context.

  python3 tools/rank_state.py candidates [--limit 10] [--all] [--focus TEXT]
  python3 tools/rank_state.py show --key K
  python3 tools/rank_state.py apply --scores FILE
  python3 tools/rank_state.py shortlist [--top 5]

candidates: compact JSON for the next leads to score, plus counts `eligible`,
`deferred`, `excluded_by_pipeline`, and `state_file_exists`. Leads whose key is
in pipeline.csv, or whose key or company name slug matches a do_not_contact
row, are excluded. Default eligibility is status `new` or `unreachable`; --all
adds `ranked` and `skipped` leads for a re-rank. --focus keeps the lead whose key equals TEXT, or leads whose company,
industry, country, signal or notes contain it.
show: {"found": true, "lead": {key, ...entry}} for the exact key, else
{"found": false}. Pipeline exclusion is ignored.
apply: --scores is a JSON array of {key, status?, fit?, score?, notes?} (or
scores{icp_fit,need,timing,reachability,value} instead of score). Writes the
given fields back; fit defaults to the score band (high >= 70, medium 50-69,
low < 50); ranked_at is set for ranked/disqualified. A disqualified lead always gets
fit null (its score may be stored). Unknown keys are listed
under unknown_keys.
shortlist: ranked high/medium leads not in the pipeline, best score first.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from lead_key import dnc_keys_and_slugs, force_utf8_output, is_dnc, load_seen, pipeline_keys, save_json, seen_path

WEIGHTS = {"icp_fit": 0.30, "need": 0.30, "timing": 0.20, "reachability": 0.10, "value": 0.10}
APPLY_STATUSES = ("new", "ranked", "skipped", "unreachable", "disqualified", "pitched")
COMPACT = ("company", "website", "country", "industry", "size", "signal", "source_url", "notes")


def band(score: int) -> str:
    return "high" if score >= 70 else "medium" if score >= 50 else "low"


def overall(scores: dict) -> int:
    total = 0.0
    for name, weight in WEIGHTS.items():
        value = scores.get(name)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 100:
            raise ValueError(f"scores.{name} must be a number from 0 to 100")
        total += weight * value
    return int(total + 0.5)


def _focus_match(key: str, entry: dict, focus: str) -> bool:
    if key.lower() == focus.strip().lower():
        return True
    text = " ".join(str(entry.get(f) or "") for f in ("company", "industry", "country", "signal", "notes"))
    return focus.lower() in text.lower()


def cmd_candidates(args) -> int:
    _, leads = load_seen()
    in_pipeline, _ = pipeline_keys()
    dnc = dnc_keys_and_slugs()
    statuses = ("new", "unreachable", "ranked", "skipped") if args.all else ("new", "unreachable")
    excluded, eligible = 0, []
    for key, entry in leads.items():
        if not isinstance(entry, dict) or entry.get("status") not in statuses:
            continue
        if key in in_pipeline or is_dnc(key, str(entry.get("company") or ""), dnc):
            excluded += 1
        elif not args.focus or _focus_match(key, entry, args.focus):
            eligible.append((key, entry))
    eligible.sort(key=lambda kv: (str(kv[1].get("first_seen") or ""), kv[0]))
    picked = eligible[: max(args.limit, 0)]
    out = []
    for key, entry in picked:
        item = {"key": key, **{f: str(entry.get(f) or "")[:300] for f in COMPACT}}
        item["contact"] = entry.get("contact") if isinstance(entry.get("contact"), dict) else {}
        out.append(item)
    print(json.dumps({
        "eligible": len(eligible), "deferred": len(eligible) - len(picked),
        "excluded_by_pipeline": excluded, "state_file_exists": seen_path().exists(), "leads": out,
    }, ensure_ascii=False))
    return 0


def cmd_show(args) -> int:
    _, leads = load_seen()
    entry = leads.get(args.key)
    if not isinstance(entry, dict):
        print(json.dumps({"found": False}))
        return 0
    print(json.dumps({"found": True, "lead": {"key": args.key, **entry}}, ensure_ascii=False))
    return 0


def _read_scores(path: Path) -> list:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read {path}: {exc}") from exc
    if isinstance(data, dict):
        data = data.get("scores") or data.get("results")
    if not isinstance(data, list):
        raise ValueError("scores must be a JSON array")
    return data


def cmd_apply(args) -> int:
    rows = _read_scores(args.scores)
    doc, leads = load_seen()
    updated, invalid, unknown = [], [], []
    today = date.today().isoformat()
    for index, row in enumerate(rows):
        try:
            if not isinstance(row, dict) or not isinstance(row.get("key"), str):
                raise ValueError("needs a string key")
            if not isinstance(leads.get(row["key"]), dict):
                unknown.append(row["key"])
                continue
            entry = leads[row["key"]]
            score = row.get("score")
            if score is None and isinstance(row.get("scores"), dict):
                score = overall(row["scores"])
            if score is not None and (isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 <= score <= 100):
                raise ValueError("score must be a number from 0 to 100")
            status = row.get("status") or ("ranked" if score is not None else entry.get("status", "new"))
            if status not in APPLY_STATUSES:
                raise ValueError(f"invalid status {status!r}")
            fit = row.get("fit")
            if fit is not None and fit not in ("high", "medium", "low"):
                raise ValueError(f"invalid fit {fit!r}")
            notes = row.get("notes", entry.get("notes", ""))
            if not isinstance(notes, str):
                raise ValueError("notes must be a string")
        except ValueError as exc:
            invalid.append({"index": index, "key": row.get("key") if isinstance(row, dict) else None, "error": str(exc)})
            continue
        entry["status"], entry["notes"] = status, notes
        if score is not None:
            entry["score"] = int(score + 0.5)
            entry["fit"] = fit or band(entry["score"])
        elif fit is not None:
            entry["fit"] = fit
        if status == "disqualified":
            entry["fit"] = None
        if status in ("ranked", "disqualified"):
            entry["ranked_at"] = today
        updated.append(row["key"])
    if updated:
        save_json(seen_path(), doc)
    print(json.dumps({"updated": updated, "unknown_keys": unknown, "invalid": invalid}, ensure_ascii=False))
    return 1 if invalid else 0


def cmd_shortlist(args) -> int:
    _, leads = load_seen()
    in_pipeline, _ = pipeline_keys()
    dnc = dnc_keys_and_slugs()
    ranked = [
        (key, e) for key, e in leads.items()
        if isinstance(e, dict) and e.get("status") == "ranked" and e.get("fit") in ("high", "medium")
        and isinstance(e.get("score"), (int, float)) and key not in in_pipeline
        and not is_dnc(key, e.get("company", ""), dnc)
    ]
    ranked.sort(key=lambda kv: (-kv[1]["score"], kv[0]))
    top = [
        {"key": k, "company": e.get("company", ""), "website": e.get("website", ""), "fit": e["fit"],
         "score": e["score"], "signal": e.get("signal", ""), "contact": e.get("contact") or {}, "notes": e.get("notes", "")}
        for k, e in ranked[: max(args.top, 0)]
    ]
    print(json.dumps({"shortlist": top, "ranked_eligible": len(ranked)}, ensure_ascii=False))
    return 0


def main() -> int:
    force_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    cand = sub.add_parser("candidates")
    cand.add_argument("--limit", type=int, default=10)
    cand.add_argument("--all", action="store_true")
    cand.add_argument("--focus", default="")
    show = sub.add_parser("show")
    show.add_argument("--key", required=True)
    app = sub.add_parser("apply")
    app.add_argument("--scores", type=Path, required=True)
    short = sub.add_parser("shortlist")
    short.add_argument("--top", type=int, default=5)
    args = parser.parse_args()
    try:
        return {"candidates": cmd_candidates, "show": cmd_show, "apply": cmd_apply, "shortlist": cmd_shortlist}[args.command](args)
    except ValueError as exc:
        print(f"rank_state: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
