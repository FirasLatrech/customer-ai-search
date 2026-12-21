#!/usr/bin/env python3
"""Canonical lead key, plus the small I/O helpers the state tools share.

Key = registrable domain of the company website (acme.com), lowercased, www.
stripped. With no website, or a shared host (linkedin.com, github.com, an IP
address ...): name:<slug of the company name>. Shared suffixes such as
github.io or myshopify.com keep the full host.

Usage:
  python3 tools/lead_key.py --company "Acme Inc" [--website https://www.acme.com/about]
  python3 tools/lead_key.py --audit

--audit reports malformed keys and duplicate leads in prospects/seen_leads.json.
Exit 0 when a key is produced or the audit is clean; 1 on an audit finding or a
missing company and website.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import ipaddress
import json
import os
import re
import sys
import tempfile
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit

PIPELINE_COLUMNS = [
    "date", "company", "key", "website", "contact_name", "contact_role", "channel", "status",
    "fit", "score", "deal_value", "next_step", "next_date", "notes", "outreach_dir", "source",
]
FINAL_STATUSES = ("won", "lost", "no_response", "do_not_contact")

SLUG_MAX = 60
HASH_LEN = 8
_NON_SLUG = re.compile(r"[^a-z0-9]+")
_DOMAIN_KEY = re.compile(r"^[a-z0-9-]+(\.[a-z0-9-]+)+$")
_NAME_KEY = re.compile(r"^name:[a-z0-9-]+$")
_SECOND_LEVEL = {"co", "com", "org", "net", "gov", "ac", "edu"}
# Hosts that belong to many companies: no domain key, fall back to the name slug.
_AGGREGATORS = {
    "linkedin.com", "crunchbase.com", "facebook.com", "instagram.com", "x.com", "twitter.com",
    "youtube.com", "medium.com", "github.com", "notion.site", "google.com", "apple.com",
}
# Shared suffixes: the subdomain is the company, so the full host is the key.
_SHARED_SUFFIXES = {
    "github.io", "myshopify.com", "wixsite.com", "webflow.io", "vercel.app", "netlify.app",
    "herokuapp.com", "blogspot.com", "wordpress.com", "substack.com",
}


def root() -> Path:
    return Path(os.environ.get("CAS_ROOT") or Path(__file__).resolve().parent.parent)


def seen_path() -> Path:
    return root() / "prospects" / "seen_leads.json"


def pipeline_path() -> Path:
    return root() / "pipeline.csv"


def force_utf8_output() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def slugify(text: str) -> str:
    folded = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode("ascii")
    return _NON_SLUG.sub("-", folded.lower()).strip("-")


def domain_of(website: str) -> str:
    """Registrable domain of a URL or bare host, or '' when there is none."""
    value = (website or "").strip()
    if not value:
        return ""
    if "://" not in value:
        value = "//" + value
    try:
        host = (urlsplit(value).hostname or "").lower().strip(".")
    except ValueError:
        return ""
    try:
        ipaddress.ip_address(host)
        return ""
    except ValueError:
        pass
    try:
        host = host.encode("idna").decode("ascii")
    except UnicodeError:
        return ""
    if host.startswith("www."):
        host = host[4:]
    labels = host.split(".")
    if len(labels) < 2 or not all(labels):
        return ""
    keep = 3 if len(labels) >= 3 and len(labels[-1]) == 2 and labels[-2] in _SECOND_LEVEL else 2
    registrable = ".".join(labels[-keep:])
    if registrable in _AGGREGATORS:
        return ""
    if registrable in _SHARED_SUFFIXES:
        return host
    return registrable


def make_key(company: str, website: str = "") -> str:
    domain = domain_of(website)
    if domain:
        return domain
    full = slugify(company)
    if not full:
        if not (company or "").strip():
            raise ValueError("need a company name or a website")
        return "name:" + hashlib.sha1(str(company).encode("utf-8")).hexdigest()[:HASH_LEN]
    if len(full) <= SLUG_MAX:
        return "name:" + full
    suffix = hashlib.sha1(full.encode("utf-8")).hexdigest()[:HASH_LEN]
    return "name:" + full[:SLUG_MAX].rstrip("-") + "-" + suffix


def is_valid_key(key: str) -> bool:
    return bool(isinstance(key, str) and (_DOMAIN_KEY.match(key) or _NAME_KEY.match(key)))


def folder_name(key: str) -> str:
    if key.startswith("name:"):
        key = key[len("name:"):]
    return re.sub(r"[^a-z0-9.-]", "-", key)


def save_json(path: Path, doc: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix="." + path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(doc, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def load_seen() -> tuple[dict, dict]:
    """(document, leads). A missing file is empty; an unreadable one raises ValueError."""
    path = seen_path()
    if not path.exists():
        doc = {"version": 1, "leads": {}}
        return doc, doc["leads"]
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read {path}: {exc}") from exc
    if not isinstance(doc, dict) or not isinstance(doc.get("leads", {}), dict):
        raise ValueError(f"{path} must be an object with a leads object")
    doc.setdefault("version", 1)
    leads = doc.setdefault("leads", {})
    return doc, leads


def read_pipeline() -> list:
    path = pipeline_path()
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = [{k: (v or "").strip() for k, v in row.items() if k} for row in csv.DictReader(handle)]
    for row in rows:
        if not row.get("key"):
            try:
                row["key"] = make_key(row.get("company", ""), row.get("website", ""))
            except ValueError:
                row["key"] = ""
    return rows


def pipeline_keys() -> tuple[set, set]:
    """(all keys in the pipeline, keys with a do_not_contact row)."""
    rows = read_pipeline()
    return {r["key"] for r in rows if r["key"]}, {r["key"] for r in rows if r["key"] and r.get("status") == "do_not_contact"}


def dnc_keys_and_slugs() -> tuple[set, set]:
    """(keys, company slugs) of every do_not_contact pipeline row."""
    rows = [r for r in read_pipeline() if r.get("status") == "do_not_contact"]
    return {r["key"] for r in rows if r["key"]}, {slugify(r.get("company", "")) for r in rows} - {""}


def is_dnc(key: str, company: str, dnc: tuple) -> bool:
    """True when the key or the company's name slug is do-not-contact."""
    keys, slugs = dnc
    return key in keys or slugify(company) in slugs


def exportable_pipeline_rows(rows: list, open_only: bool = False) -> tuple[list, int]:
    """Return (numbered rows, skipped count), enforcing company-wide opt-outs.

    Numbers refer to the original one-based pipeline row positions. Inspect
    all opt-outs before filtering, including historical closed rows.
    """
    blocked = [row for row in rows if row.get("status") == "do_not_contact"]
    dnc = (
        {row["key"] for row in blocked if row.get("key")},
        {slugify(row.get("company", "")) for row in blocked} - {""},
    )
    selected = []
    for number, row in enumerate(rows, 1):
        status = row.get("status", "")
        if status == "do_not_contact" or is_dnc(row.get("key", ""), row.get("company", ""), dnc):
            continue
        if open_only and status in FINAL_STATUSES:
            continue
        selected.append((number, row))
    return selected, len(rows) - len(selected)


def audit() -> int:
    try:
        _, leads = load_seen()
    except ValueError as exc:
        print(f"lead_key: {exc}", file=sys.stderr)
        return 1
    problems = []
    canonical = {}
    for key, entry in leads.items():
        if not is_valid_key(key):
            problems.append(f"malformed key: {key!r}")
        if not isinstance(entry, dict):
            problems.append(f"entry is not an object: {key!r}")
            continue
        try:
            want = make_key(entry.get("company", ""), entry.get("website", ""))
        except ValueError:
            continue
        if want != key:
            problems.append(f"key {key!r} should be {want!r}")
        canonical.setdefault(want, []).append(key)
    for want, keys in canonical.items():
        if len(keys) > 1:
            problems.append(f"duplicate lead {want!r}: {', '.join(keys)}")
    for line in problems:
        print(line)
    print(f"lead_key: {len(problems)} problem(s) in {len(leads)} lead(s)")
    return 1 if problems else 0


def main() -> int:
    force_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--company", default="")
    parser.add_argument("--website", default="")
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    if args.audit:
        return audit()
    try:
        print(make_key(args.company, args.website))
    except ValueError as exc:
        print(f"lead_key: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
