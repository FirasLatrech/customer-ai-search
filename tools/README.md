# Tools

Python 3.9+, standard library only. Every path resolves from the repo root; set `CAS_ROOT` to point the state tools at another folder (used by the tests). Missing state files count as empty, writes are atomic. Run the tests with `python3 -m unittest discover -s tests -v`.

**page_guard.py** cleans a fetched page and scans it for hidden or instruction-like text. First output line is the verdict (`page_guard: clean`, `page_guard: ⚠ ...`, or `page_guard: refused (no text to evaluate)`). Exit 0 evaluated, 1 no text, 2 gate did not run. `python3 tools/page_guard.py (--in FILE | stdin) (--html | --text) [--out FILE] [--json]`

**fetch_page.py** downloads a page with browser headers after the robots.txt check. It never prints page text (read the saved file through page_guard.py). Exit 0 fetched, 1 robots refusal, transport failure or timeout, 2 usage or path error. `python3 tools/fetch_page.py '<URL>' --out FILE`

**robots_check.py** says whether robots.txt allows a URL. `python3 tools/robots_check.py '<URL>'`

**page_decode.py** is the shared charset decoder used by page_guard.py and fetch_page.py. It has no CLI.

**lead_key.py** prints the lead key: the registrable domain of the website, else `name:<slug>`. Shared hosts (linkedin.com, crunchbase.com, facebook.com, instagram.com, x.com, twitter.com, youtube.com, medium.com, github.com, notion.site, google.com, apple.com) and IP addresses fall back to the name slug; shared suffixes (github.io, myshopify.com, wixsite.com, webflow.io, vercel.app, netlify.app, herokuapp.com, blogspot.com, wordpress.com, substack.com) keep the full host. Unicode hosts are IDNA-encoded. The module also exposes `dnc_keys_and_slugs()` and `is_dnc()` for do-not-contact matching by key or company slug. `--audit` reports malformed or duplicate keys in `prospects/seen_leads.json`. `python3 tools/lead_key.py --company "Acme Inc" [--website https://www.acme.com/about]` and `python3 tools/lead_key.py --audit`

**find_state.py** dedups search hits against `seen_leads.json` and `pipeline.csv` (pipeline keys never; hits whose key or company slug matches a `do_not_contact` row land in `skipped_dnc`), then records the new ones. A hit's own valid `status` wins over `--status`. `--limit N` keeps the first N selected hits and works the same in both commands. `python3 tools/find_state.py candidates --results FILE [--limit N]` and `python3 tools/find_state.py record --results FILE [--status new] [--limit N]`

**rank_state.py** feeds `/rank`. `candidates` returns compact JSON for the next leads plus `eligible`, `deferred`, `excluded_by_pipeline` (pipeline keys and do-not-contact key or company slug) and `state_file_exists`; default statuses are `new` and `unreachable`, `--all` adds `ranked` and `skipped`; `--focus` matches an exact key or text. `show --key K` prints `{found, lead}` for one exact key (pipeline exclusion ignored). `apply` writes status, fit, score, notes back (unknown keys come back under `unknown_keys`; a `disqualified` status forces `fit` to null). `shortlist` lists the best ranked leads that are not in the pipeline and not do-not-contact by key or company slug. `--limit 0` returns counts only. `python3 tools/rank_state.py candidates [--limit 10] [--all] [--focus TEXT]`, `python3 tools/rank_state.py show --key K`, `python3 tools/rank_state.py apply --scores FILE`, `python3 tools/rank_state.py shortlist [--top 5]`

**pipeline.py** reads and writes `pipeline.csv` so nobody edits it by hand. `add` refuses a key with an open row, unless `--force`, and always refuses a key or company slug that matches a `do_not_contact` row (`--force` never overrides an opt-out); adding a `do_not_contact` row also flips every open row with the same key or company slug to `do_not_contact` (listed under `also_flipped`); the row comes from `--row JSON` or `--row-file FILE` (exactly one). `update` changes only the columns given and appends a dated note; the fields come from flags or from `--fields-file FILE` (JSON with any of status, note, next_step, next_date, date, deal_value), never both. `update` refuses a status change on a `do_not_contact` row (exit 1), notes still work. `check` matches by key or by company (casefolded or same slug) and prints `{exists, status, do_not_contact, date, notes, matched_by}` with `matched_by` `key`, `company` or null. `python3 tools/pipeline.py add (--row JSON | --row-file FILE) [--force]`, `python3 tools/pipeline.py update --key K ([--status S] [--note TEXT] [--next-step TEXT] [--next-date YYYY-MM-DD] [--date YYYY-MM-DD] [--deal-value V] | --fields-file FILE)`, `python3 tools/pipeline.py check --key K [--company NAME]`, `python3 tools/pipeline.py list [--open]`, `python3 tools/pipeline.py prune --keep-dnc` (rewrites the file keeping only `do_not_contact` rows, for `/reset pipeline`)

**report_data.py** prints JSON aggregates (funnel by status, outreach per week, leads found per week, open deals, leads by status and fit, `pipeline.reply_rate` and `win_rate`). Reply rate is (replied+meeting+proposal+won) over contacted-or-later (contacted, replied, meeting, proposal, won, lost, no_response); win rate is won over won+lost; both are 0..1 or null. Deal values take the first number (`10000-20000` is 10000, `1.234,56` is 1234.56, `4,000` is 4000, `€5k` is 5000, garbage 0). `python3 tools/report_data.py [--today YYYY-MM-DD]`

**html_report.py** writes the self-contained offline dashboard (inline CSS and SVG), with leads found per week, reply rate and win rate. `~` in `--out` is expanded. It prints the path, then a summary line like `open 4 | contacted 10 | reply rate 30% | won 1`. `python3 tools/html_report.py [--out reports/pipeline.html] [--today YYYY-MM-DD]`

**lint_skills.py** checks frontmatter of `.claude/skills/*/SKILL.md`, `.claude/commands/*.md`, `.claude/agents/*.md`, that backtick-quoted `tools/`, `.claude/` and `tests/` paths exist, and flags leftover job-search wording. Exit 1 on errors. `python3 tools/lint_skills.py`

## HubSpot export

**export_hubspot.py** reads the pipeline through `lead_key.read_pipeline()` and writes a local UTF-8 CSV for a single-file Companies and Deals import. It makes no API calls and never changes the pipeline. The output contains company name, company domain, deal name, pipeline, deal stage and amount. Contact details and notes are left out.

Create a JSON stage map, for example `reports/hubspot-stages.json`:

```json
{
  "drafted": "Appointment scheduled",
  "contacted": "Qualified to buy"
}
```

Use stage labels or internal values from your own HubSpot account, and add a mapping for every status you want to export. The pipeline and stages must already exist, and the stages must belong to that pipeline. The tool checks that each selected status has a mapping, but does not connect to HubSpot to validate your account settings.

```bash
python3 tools/export_hubspot.py --pipeline "Sales Pipeline" --stage-map reports/hubspot-stages.json --open
```

The default output is `reports/hubspot.csv`; change it with `--out FILE`. Relative paths, including the stage map, resolve under `CAS_ROOT` or the workspace root. `~` is expanded. Exit 0 means the CSV was written; exit 1 means invalid data or an I/O error; exit 2 means invalid CLI usage. The tool prints only the path and row counts.

- Opt-outs are always excluded, together with every row matching their lead key or company name slug. There is no override flag.
- `--open` also excludes `won`, `lost` and `no_response`. Without it, those rows need stage mappings too.
- Amounts must be plain nonnegative decimals such as `1200.50`, or blank. Currency symbols, ranges and estimates such as `€5k` must be resolved first. An invalid amount or missing mapping leaves any previous export untouched.
- Deal names include the source date and pipeline row number, so separate opportunities for the same company stay separate. Filtering with `--open` keeps the original row numbers.
- Companies without a usable website are exported by name. No domain is guessed from a shared host or an IP address.

Review the CSV, then choose Companies and Deals in HubSpot's import tool. Map `Company name` to the company's **Name**, `Company domain name` to its matching company property, and the remaining columns to deal properties. Use company domain as the company identifier where available. Name-only companies require extra care to avoid duplicates. This export has no HubSpot Record IDs, so repeating a deal import can create duplicates; it is not an update or sync tool. See [HubSpot's import format and property requirements](https://knowledge.hubspot.com/import-and-export/set-up-your-import-file).

## Notion export

**export_notion.py** reads the pipeline through `lead_key.read_pipeline()` and writes a local UTF-8 CSV. It makes no API calls and leaves the source pipeline unchanged.

```bash
python3 tools/export_notion.py
python3 tools/export_notion.py --open --out reports/open-pipeline.csv
```

The default output is `reports/notion.csv`. Relative output paths resolve under `CAS_ROOT` or the workspace root; `~` is expanded. Exit 0 means the CSV was written, 1 means a data or I/O error, and 2 means invalid CLI usage. Only the output path and row counts are printed.

- Both exporters share the company-wide opt-out filter. A `do_not_contact` row excludes every matching lead key or company name slug, including historical rows. No flag overrides this.
- `--open` also excludes `won`, `lost` and `no_response`.
- `Name` is the first column and contains the company name, falling back to the website domain when needed. Rows without either are rejected.
- `Date` and `Next date` convert valid `YYYY-MM-DD` values to Notion's `MM/DD/YYYY` import format. Blank dates stay blank. Invalid selected dates leave any previous export untouched.
- Deal values stay as written, including estimates such as `€5k`; the exporter does not guess a currency or amount. Contact details, private notes and outreach folder paths are omitted.

Review the file before uploading it. In Notion, choose **Settings**, **Import**, **CSV**, then select the file and map the columns:

| CSV column | Notion property type |
|---|---|
| Name | Title |
| Lead key, Fit, Next step, Source | Text |
| Website | URL |
| Status | Select or Text |
| Score | Number, or Text if your scores use labels |
| Deal value | Text, so estimates and currency text are preserved |
| Date, Next date | Date |

If values contain commas, map them to Text rather than Select. CSV imports add rows; they do not update existing rows. Repeated imports can create duplicates even when `Lead key` matches. No relations, formulas or rollups are created. See [Notion's CSV import instructions](https://www.notion.com/help/import-data-into-notion#csv).
