<p align="center"><img src="assets/brand/logo.svg" alt="Customer AI Search" width="520"></p>

<p align="center">
  <a href="https://github.com/FirasLatrech/customer-ai-search/actions/workflows/ci.yml"><img src="https://github.com/FirasLatrech/customer-ai-search/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-14213D" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/built%20for-Claude%20Code-F4A300" alt="Built for Claude Code">
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/PRs-welcome-2A7F7A" alt="PRs welcome"></a>
</p>

<p align="center"><b>Find the right B2B customers, research them and draft the first message. On your machine. You press send.</b></p>

# Customer AI Search

A Claude Code workspace that finds, qualifies and drafts outreach to B2B customers for your own offer. You describe what you sell and who buys it. Claude finds companies, scores them against your ideal customer profile (ICP), researches the good ones and writes the cold email, LinkedIn note and follow-ups. You review and send. Nothing is ever sent for you.

Fork it, run `/setup` once, and you have a prospecting assistant that knows your offer, your proof and your ideal customer. No SaaS account and no per-seat price. Your pipeline and drafts are plain local files; the only outside services are Claude itself and the web pages it reads.

Structure adapted from [ai-job-search](https://github.com/ai-job-search-dev/ai-job-search) by Mads Lorentzen (MIT): same drafter-reviewer idea, pointed at customers instead of jobs. Not affiliated with Anthropic.

## Requirements

- Claude Code
- Python 3.9 or newer (the tools use the standard library only)
- Optional: Bun, only for lead-source CLIs you add with `/add-source`

## Quick start

1. Open this folder in Claude Code.
2. `/setup` builds your seller profile and ICP from your documents, your website or an interview.
3. `/today` is the daily habit: what is due, what to send, who to follow up with, what to pitch next. Run it every morning (`/today week` on Fridays).
4. `/find` looks for prospect companies and records them.
5. `/rank` scores the new leads against your ICP and shows a shortlist.
6. `/pitch <company>` researches one lead and drafts the outreach.
7. `/meeting <company>` prepares a discovery call or demo.
8. `/outcome` records replies, drafts follow-ups and closes stale leads.
9. `/report` builds an offline pipeline dashboard.

`examples/demo/` holds one complete, fictional lead (research, email in English and French, LinkedIn, follow-ups, meeting prep, pipeline row). It is the quality reference for your own drafts.

## Commands

| Command | What it does |
|---|---|
| `/setup` | Builds your seller profile and ICP from `documents/` (Path A), your website (Path B) or an interview (Path C) |
| `/today [week]` | Read-only daily briefing: due items, unsent drafts, follow-ups, stale leads, top shortlist, funnel, and up to 5 commands to run. `week` adds a weekly review |
| `/find [focus] [broad] [--limit N]` | Searches for prospect companies, skips ones already seen, records new leads |
| `/rank [focus] [--all] [--limit N] [--top N]` | Scores leads in batches against the ICP and writes the scores back |
| `/pitch <company or domain or URL> [--channel email\|linkedin\|both]` | Evaluates one lead, researches it, drafts and reviews outreach, writes files |
| `/meeting <company> [discovery\|demo\|negotiation] [--roleplay]` | Meeting prep pack, likely objections, qualification questions, buyer roleplay |
| `/outcome [company] \| followup [N] \| stale [N]` | Updates pipeline status, drafts follow-ups, sweeps stale leads, records opt-outs |
| `/report` | Writes `reports/pipeline.html` and prints a funnel summary |
| `/add-source <name> <url>` | Generates a lead-source skill for a directory or marketplace, after asking |
| `/reset [profile\|pipeline\|all]` | Restores placeholders or deletes state, after confirming |

## How /pitch works

1. A read-only `prospect-fetcher` agent pulls the company's own pages. Each page goes through `tools/page_guard.py` first.
2. You see the lead evaluation (gates, scores, verified facts) and decide whether to continue.
3. The drafter writes a research brief, a cold email, a LinkedIn note and two follow-ups, using only claims from your profile and `documents/`.
4. A read-only `outreach-reviewer` agent plays the prospect's decision maker and critiques the drafts. Edits are applied.
5. The verification checklist in `CLAUDE.md` runs as pass/fail: factual, targeting, style, compliance, consistency.
6. Files are written to `outreach/<company>/` and a `drafted` row is added to `pipeline.csv`.

Nothing is sent. You copy the draft into your own mailbox or LinkedIn.

## Files and data

`pipeline.csv` is created on first write. Header:

```
date,company,key,website,contact_name,contact_role,channel,status,fit,score,deal_value,next_step,next_date,notes,outreach_dir,source
```

- `tools/pipeline.py` is the only way to read and write `pipeline.csv` (list, add, update). Other tools in `tools/` handle page fetching, lead keys, ranking state and reports.
- `examples/demo/` is a fictional worked example of one finished lead, the bar drafts should meet.
- `prospects/seen_leads.json` holds every lead found, with status and score. Tools query it; it is never pasted into the chat.
- `outreach/<company>/` holds `research.md`, `email.md`, `linkedin.md`, `followups.md` and `outcome.md` for each pitched lead. The folder name comes from the lead key, see `documents/README.md`.
- `company_research/` caches research per domain.
- `documents/` is where you put case studies, testimonials, pitch material, website copies and past outreach for `/setup`.
- `reports/` holds generated HTML reports.

All of these are gitignored. Only the folder skeleton is tracked.

## HubSpot export

Export company and deal rows to a local CSV with `tools/export_hubspot.py`. Supply your HubSpot pipeline and a JSON map from local statuses to its deal stages. `--open` limits the export to open rows. Opted-out companies are always excluded, and nothing is uploaded. See the [export setup and import steps](tools/README.md#hubspot-export).

## Notion export

Export pipeline rows to a local CSV with `python3 tools/export_notion.py`. Use `--open` for open rows only. Opted-out companies are always excluded. Dates are formatted for Notion import, and nothing is uploaded. See the [Notion export and property mapping](tools/README.md#notion-export).

## Privacy and compliance

Your offer, pricing, pipeline and drafts stay on your machine. Fetched web pages are treated as untrusted data (see `SECURITY.md`).

Outreach follows `.claude/skills/customer-outreach-assistant/11-compliance.md`: only business contact data the person or company published, no guessed or scraped personal addresses, robots.txt respected, an opt-out line and sender identity in every email, a mailing address where CAN-SPAM applies, and a lawful basis note for EU and UK prospects. An opt-out sets `do_not_contact` and the company is excluded from every later search. This is a working aid, not legal advice. You are responsible for the messages you send.

## Roadmap

- Gmail reply sync (`/gmail-sync`) to detect replies and opt-outs
- `/expand` to mine your site and LinkedIn for more proof points
- Sequence scheduler reminders
- Multi-language templates (French, Arabic)

## Contributing

Lead sources for new countries, search queries in other languages, objection handling and CRM exports are the most useful contributions. Read [CONTRIBUTING.md](CONTRIBUTING.md), pick a [`good first issue`](https://github.com/FirasLatrech/customer-ai-search/labels/good%20first%20issue), or share what worked for you in [Discussions](https://github.com/FirasLatrech/customer-ai-search/discussions).

If it saves you time, a star helps other sellers find it.

## License

MIT. See `LICENSE`, which also carries the notice for the portions derived from ai-job-search.
