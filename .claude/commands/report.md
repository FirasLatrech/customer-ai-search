# /report - Generate the Pipeline Dashboard

Generate a self-contained HTML dashboard from `pipeline.csv` and `prospects/seen_leads.json`. The output is one `.html` file that opens in a browser offline: system fonts, light and dark themes, CSS and SVG charts, no network requests.

`tools/report_data.py` computes every figure and `tools/html_report.py` renders it. Do not recompute figures in the conversation and do not edit the generated HTML by hand.

---

## Step 0: Parse Arguments

`$ARGUMENTS` may contain:

- Nothing: write `reports/pipeline.html`
- A path ending in `.html` (e.g. `/report ~/Desktop/pipeline.html`): pass it as `--out`. If the user gave another extension, say so and suggest the `.html` name instead of running it.

---

## Step 1: Check the Data

If neither `pipeline.csv` nor `prospects/seen_leads.json` exists, say there is nothing to report yet and suggest `/find` then `/pitch`. Stop.

## Step 2: Generate

> **Windows:** run the tools as `python`, not `python3`.

```bash
python3 tools/html_report.py [--out <path>]
```

Optional, for the funnel summary in Step 3:

```bash
python3 tools/report_data.py
```

Never paste the JSON into the reply; read the few figures you need.

What the page shows, per `tools/report_data.py`:

- Funnel, by fit, outreach over time, leads found per week, reply rate, win rate, and an open deals table.
- `drafted` rows are counted on their own and never in reply or win rates, because nothing was sent.
- `do_not_contact` and `lost` rows are final; `not_now` is open with its `next_date`.

## Step 3: Confirm

`html_report.py` prints the output path and a one-line summary (open, contacted, reply rate, won). Relay both, and say the file opens directly in a browser (this command cannot open one). Add a two-line funnel summary: how many leads found, ranked, pitched, contacted, replied, and won. Name any unrecognised status value once.

Suggest re-running `/report` after `/pitch` or `/outcome` changes the pipeline.

---

## Rules

- **Data-only.** Reads and renders; never writes `pipeline.csv` or `seen_leads.json`.
- **Idempotent.** Re-running overwrites the previous report at the same path.
- **No fabrication.** Every number comes from the CSV or the lead state through the tools.
