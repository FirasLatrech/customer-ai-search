#!/usr/bin/env python3
"""JSON aggregates from pipeline.csv and prospects/seen_leads.json.

  python3 tools/report_data.py [--today YYYY-MM-DD]

Prints funnel by status, outreach per week, leads found per week (seen_leads
first_seen), open deals (with next_date and an overdue flag), lead counts by
status and fit, and reply and win rates. Missing files count as empty.
reply_rate = (replied+meeting+proposal+won) / contacted-or-later (contacted,
replied, meeting, proposal, won, lost, no_response); win_rate = won / (won+lost).
Rates are 0..1 floats, null when the denominator is 0.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import date, timedelta

from lead_key import FINAL_STATUSES, force_utf8_output, load_seen, read_pipeline

FUNNEL = ("drafted", "contacted", "replied", "meeting", "proposal", "won", "lost", "no_response", "not_now", "do_not_contact")
REPLIED = ("replied", "meeting", "proposal", "won")
CONTACTED_OR_LATER = ("contacted", "replied", "meeting", "proposal", "won", "lost", "no_response")
FITS = ("high", "medium", "low", "unranked")


def parse_date(value):
    try:
        return date.fromisoformat((value or "").strip()[:10])
    except ValueError:
        return None


def parse_money(value) -> float:
    """First number in the text: thousands separators dropped, 1.234,56 and 4,000
    understood, a k suffix means thousands. Garbage is 0."""
    match = re.search(r"\d[\d.,]*", value or "")
    if not match:
        return 0.0
    token = match.group().rstrip(".,")
    if "." in token and "," in token:
        decimal = "." if token.rfind(".") > token.rfind(",") else ","
        other = "," if decimal == "." else "."
        token = token.replace(other, "").replace(decimal, ".")
    elif "," in token:
        token = token.replace(",", "") if re.fullmatch(r"\d{1,3}(,\d{3})+", token) else token.replace(",", ".")
    elif token.count(".") > 1:
        if not re.fullmatch(r"\d{1,3}(\.\d{3})+", token):
            return 0.0
        token = token.replace(".", "")
    try:
        number = float(token)
    except ValueError:
        return 0.0
    if (value or "")[match.end():match.end() + 1].lower() == "k":
        number *= 1000
    return number


def week_start(d: date) -> date:
    return d - timedelta(days=d.weekday())


def rate(part: int, whole: int):
    return round(part / whole, 3) if whole else None


def build(today: date = None) -> dict:
    today = today or date.today()
    rows = read_pipeline()
    status = Counter(r.get("status", "") for r in rows)
    funnel = [{"status": s, "count": status.get(s, 0)} for s in FUNNEL]
    funnel += [{"status": s, "count": n} for s, n in sorted(status.items()) if s and s not in FUNNEL]

    weeks = Counter()
    for r in rows:
        d = parse_date(r.get("date"))
        if d and r.get("status") != "drafted":
            weeks[week_start(d)] += 1
    outreach = [{"week": w.isoformat(), "count": n} for w, n in sorted(weeks.items())]

    open_deals = []
    for r in rows:
        if r.get("status") in FINAL_STATUSES:
            continue
        nd = parse_date(r.get("next_date"))
        open_deals.append({
            "company": r.get("company", ""), "key": r.get("key", ""), "status": r.get("status", ""),
            "contact": r.get("contact_name", ""), "channel": r.get("channel", ""),
            "deal_value": r.get("deal_value", ""), "next_step": r.get("next_step", ""),
            "next_date": nd.isoformat() if nd else "", "overdue": bool(nd and nd < today),
        })
    open_deals.sort(key=lambda d: (d["next_date"] == "", d["next_date"], d["company"]))

    _, leads = load_seen()
    lead_status, lead_fit, found_weeks = Counter(), Counter(), Counter()
    for e in leads.values():
        if isinstance(e, dict):
            first = parse_date(e.get("first_seen"))
            if first:
                found_weeks[week_start(first)] += 1
            lead_status[e.get("status") or "new"] += 1
            lead_fit[e.get("fit") if e.get("fit") in FITS else "unranked"] += 1

    contacted = sum(status.get(x, 0) for x in CONTACTED_OR_LATER)
    replied = sum(status.get(x, 0) for x in REPLIED)

    return {
        "generated": today.isoformat(),
        "pipeline": {
            "total": len(rows),
            "open": len(open_deals),
            "contacted": contacted,
            "replied": replied,
            "won": status.get("won", 0),
            "lost": status.get("lost", 0),
            "reply_rate": rate(replied, contacted),
            "win_rate": rate(status.get("won", 0), status.get("won", 0) + status.get("lost", 0)),
            "open_value": sum(parse_money(r.get("deal_value")) for r in rows if r.get("status") not in FINAL_STATUSES),
            "won_value": sum(parse_money(r.get("deal_value")) for r in rows if r.get("status") == "won"),
        },
        "funnel": funnel,
        "outreach_by_week": outreach,
        "leads_by_week": [{"week": w.isoformat(), "count": n} for w, n in sorted(found_weeks.items())],
        "open_deals": open_deals,
        "leads": {
            "total": sum(lead_status.values()),
            "by_status": dict(sorted(lead_status.items())),
            "by_fit": {f: lead_fit.get(f, 0) for f in FITS},
        },
    }


def main() -> int:
    force_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--today", help="override today's date (YYYY-MM-DD)")
    args = parser.parse_args()
    today = parse_date(args.today) if args.today else None
    if args.today and today is None:
        print("report_data: --today must be YYYY-MM-DD", file=sys.stderr)
        return 1
    try:
        print(json.dumps(build(today), ensure_ascii=False, indent=2))
    except ValueError as exc:
        print(f"report_data: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
