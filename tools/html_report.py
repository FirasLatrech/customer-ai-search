#!/usr/bin/env python3
"""Self-contained offline pipeline dashboard (inline CSS and SVG, no external assets).

  python3 tools/html_report.py [--out reports/pipeline.html] [--today YYYY-MM-DD]

Shows the funnel by status, leads by fit, leads found per week, outreach per
week, reply and win rates and a table of open deals with next_date. --out is
relative to the repo root (or CAS_ROOT), "~" is expanded. Prints the path, then
a one-line summary such as "open 4 | contacted 10 | reply rate 30% | won 1".
"""
from __future__ import annotations

import argparse
import os
import sys
import tempfile
from html import escape as esc
from pathlib import Path

from lead_key import force_utf8_output, root
from report_data import build, parse_date

CSS = """
:root{--bg:#fff;--fg:#1d2433;--mute:#6b7385;--line:#e3e6ee;--bar:#2f6fed;--bar2:#16a37f;--warn:#c2410c}
@media(prefers-color-scheme:dark){:root{--bg:#12151c;--fg:#e8ebf2;--mute:#9aa3b5;--line:#2a3040;--bar:#6b9bff;--bar2:#3ac9a3;--warn:#fb923c}}
body{margin:0;padding:24px;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif;max-width:960px;margin:auto}
h1{font-size:22px;margin:0 0 4px}h2{font-size:16px;margin:28px 0 8px}p.sub{color:var(--mute);margin:0}
.cards{display:flex;gap:12px;flex-wrap:wrap;margin-top:16px}.card{border:1px solid var(--line);border-radius:8px;padding:10px 14px;min-width:120px}
.card b{display:block;font-size:20px}.card span{color:var(--mute);font-size:13px}
svg text{fill:var(--fg);font-size:12px}svg .m{fill:var(--mute)}
table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);font-size:14px}
th{color:var(--mute);font-weight:600}.over{color:var(--warn);font-weight:600}.empty{color:var(--mute)}
"""


def hbars(pairs, color="--bar") -> str:
    """Horizontal bar chart as inline SVG; pairs = [(label, count)]."""
    if not pairs:
        return '<p class="empty">No data yet.</p>'
    top = max(n for _, n in pairs) or 1
    h = 26 * len(pairs) + 4
    rows = []
    for i, (label, n) in enumerate(pairs):
        y = 4 + 26 * i
        w = round(n / top * 300)
        rows.append(
            f'<text x="0" y="{y + 14}">{esc(str(label))}</text>'
            f'<rect x="130" y="{y}" width="{w}" height="18" rx="3" fill="var({color})"/>'
            f'<text x="{136 + w}" y="{y + 14}">{n}</text>'
        )
    return f'<svg role="img" width="520" height="{h}" viewBox="0 0 520 {h}">{"".join(rows)}</svg>'


def columns(pairs, empty="No outreach recorded yet.", color="--bar2") -> str:
    """Vertical bars over time; pairs = [(label, count)]."""
    if not pairs:
        return f'<p class="empty">{empty}</p>'
    top = max(n for _, n in pairs) or 1
    slot = max(28, min(60, 900 // len(pairs)))
    width = slot * len(pairs) + 10
    parts = []
    for i, (label, n) in enumerate(pairs):
        h = round(n / top * 120)
        x = 5 + i * slot
        parts.append(
            f'<rect x="{x}" y="{140 - h}" width="{slot - 8}" height="{h}" rx="3" fill="var({color})"/>'
            f'<text x="{x}" y="{134 - h}">{n}</text>'
            f'<text class="m" x="{x}" y="156">{esc(label[5:])}</text>'
        )
    return f'<svg role="img" width="{width}" height="164" viewBox="0 0 {width} 164">{"".join(parts)}</svg>'


def table(deals) -> str:
    if not deals:
        return '<p class="empty">No open deals.</p>'
    body = []
    for d in deals:
        when = esc(d["next_date"]) or "-"
        cls = ' class="over"' if d["overdue"] else ""
        body.append(
            f'<tr><td>{esc(d["company"])}</td><td>{esc(d["status"])}</td><td>{esc(d["contact"])}</td>'
            f'<td>{esc(d["deal_value"])}</td><td>{esc(d["next_step"])}</td><td{cls}>{when}</td></tr>'
        )
    head = "".join(f"<th>{h}</th>" for h in ("Company", "Status", "Contact", "Value", "Next step", "Next date"))
    return f'<table><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table>'


def pct(value) -> str:
    return "n/a" if value is None else f"{round(value * 100)}%"


def summary(d: dict) -> str:
    p = d["pipeline"]
    return f'open {p["open"]} | contacted {p["contacted"]} | reply rate {pct(p["reply_rate"])} | won {p["won"]}'


def render(d: dict) -> str:
    p, leads = d["pipeline"], d["leads"]
    funnel = [(f["status"], f["count"]) for f in d["funnel"] if f["count"]]
    fit = [(k, v) for k, v in leads["by_fit"].items()]
    weeks = [(w["week"], w["count"]) for w in d["outreach_by_week"]]
    found = [(w["week"], w["count"]) for w in d["leads_by_week"]]
    cards = "".join(
        f'<div class="card"><b>{esc(str(v))}</b><span>{esc(k)}</span></div>'
        for k, v in (("pipeline rows", p["total"]), ("open deals", p["open"]), ("open value", f'{p["open_value"]:g}'),
                     ("won value", f'{p["won_value"]:g}'), ("leads found", leads["total"]),
                     ("reply rate", pct(p["reply_rate"])), ("win rate", pct(p["win_rate"])))
    )
    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>Pipeline report</title><style>{CSS}</style></head><body>"
        f'<h1>Pipeline report</h1><p class="sub">Generated {esc(d["generated"])}</p>'
        f'<div class="cards">{cards}</div>'
        f"<h2>Funnel by status</h2>{hbars(funnel)}"
        f"<h2>Leads by fit</h2>{hbars(fit, '--bar2')}"
        f"<h2>Leads found per week (week starting)</h2>{columns(found, 'No leads found yet.', '--bar')}"
        f"<h2>Outreach per week (week starting)</h2>{columns(weeks)}"
        f"<h2>Open deals</h2>{table(d['open_deals'])}"
        "</body></html>\n"
    )


def write_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".pipeline.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def main() -> int:
    force_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=Path("reports/pipeline.html"))
    parser.add_argument("--today")
    args = parser.parse_args()
    today = parse_date(args.today) if args.today else None
    if args.today and today is None:
        print("html_report: --today must be YYYY-MM-DD", file=sys.stderr)
        return 1
    out = args.out.expanduser()
    out = out if out.is_absolute() else root() / out
    try:
        data = build(today)
        write_atomic(out, render(data))
    except (OSError, ValueError) as exc:
        print(f"html_report: {exc}", file=sys.stderr)
        return 1
    print(out)
    print(summary(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
