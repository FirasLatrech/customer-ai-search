# /reset - Reset Profile or Pipeline Data

You are resetting parts of the workspace to a blank state. **This command is destructive.** Nothing is deleted or overwritten until the user explicitly confirms the exact list. Follow these steps in order.

---

## Step 0: Parse Scope

`$ARGUMENTS` may be `profile`, `pipeline`, or `all` (both).

- `profile`: clears the seller profile and ICP from the skill files and `CLAUDE.md`. Framework rules, scoring, templates and writing rules stay. Use it to re-run `/setup` from scratch.
- `pipeline`: deletes the working state: leads found, pipeline, outreach drafts, research cache, reports.
- `all`: both.

If `$ARGUMENTS` is empty or unrecognised, ask which one, list the three options in one line each, and wait.

`documents/` (the user's own case studies, testimonials, pitch material) is never touched by this command. If the user wants those deleted, tell them to remove the files themselves.

---

## Step 1: Show Exactly What Will Change

List real paths with a status for each. Check what exists first (`ls`, `wc -l`, `grep -c` for rows); do not read data files into the conversation.

### `profile` scope: content is cleared, structure kept

| File | What is cleared | What stays |
|------|-----------------|------------|
| `.claude/skills/customer-outreach-assistant/01-offer-profile.md` | all seller, offer, pricing and proof content | headings |
| `.claude/skills/customer-outreach-assistant/02-ideal-customer-profile.md` | industries, sizes, geographies, personas, triggers, deal-breakers | headings |
| `.claude/skills/customer-outreach-assistant/03-writing-style.md` | any "patterns observed" or personal voice section | writing rules |
| `.claude/skills/customer-outreach-assistant/04-lead-evaluation.md` | personalized ICP weights, target deal size, geography and language constraints | gates, dimensions, weights, bands |
| `.claude/skills/customer-outreach-assistant/05-email-templates.md` and `06-linkedin-templates.md` | the sender identity, signature and opt-out wording blocks | template structures |
| `.claude/skills/customer-outreach-assistant/08-objection-handling.md` | offer-specific answers | objection list |
| `.claude/skills/prospect-finder/search-queries.md` | industry, city, role and keyword terms | query structure |
| `CLAUDE.md` | the seller profile section | everything else |

Report each as `has content` or `already empty`. Say that `/reset profile` follows what `/setup` writes: if `/setup` fills a file, it is listed here.

### `pipeline` scope: files are deleted

List each with its size or count:

- `pipeline.csv` (rows: N; do_not_contact rows kept by default: M)
- `prospects/seen_leads.json` (leads: N)
- `outreach/*/` (folders: N, files: M)
- `company_research/*` (files: N)
- `reports/*` (files: N)

By default `pipeline.csv` is not deleted: `python3 tools/pipeline.py prune --keep-dnc` rewrites it keeping only the `do_not_contact` rows, so opt-outs survive. Count them (`grep -c ",do_not_contact," pipeline.csv`) and show the count. Deleting the do-not-contact rows too needs a **second, explicit yes** (ask it separately after the first `yes`) with this warning: **this breaks the compliance rule in `11-compliance.md`**, every opt-out is lost and opted-out companies could be pitched again. Offer to export those keys to a file outside the repo first (the user decides where). Never delete them silently.

Folders themselves (`outreach/`, `prospects/`, `company_research/`, `reports/`) are kept; `documents/README.md` and skeleton files like `.gitkeep` are kept.

---

## Step 2: Require Explicit Confirmation

After the list, ask exactly:

> **Type `yes` to reset `<scope>`, or anything else to cancel.** This cannot be undone.

Wait. Only the word `yes` (any case) proceeds. Anything else: "Cancelled. Nothing was changed." and stop. The `pipeline` scope deletes the `do_not_contact` rows only after a second, separate `yes` to the warning in Step 1; the first `yes` keeps them (`prune --keep-dnc`). A confirmation for one scope does not cover another; with `all`, the single `yes` covers the full list shown.

---

## Step 3: Execute

### Profile reset
For each file in the table:

1. Read it. Keep every heading and all framework content named in "What stays". Replace the cleared content under each heading with one line: `<!-- run /setup to fill this section -->`.
2. Use Edit for partial clears and Write only for a file that is entirely personal (`01`, `02`). After writing, re-read the headings to confirm they survived.
3. If a file is missing, skip it and say so; do not create it.
4. `CLAUDE.md`: clear only the seller profile section the same way and leave rules, tool docs and the verification checklist alone.

### Pipeline reset
Delete with explicit paths, never a wildcard on a parent folder:

```bash
python3 tools/pipeline.py prune --keep-dnc   # default: opt-outs stay
rm -f prospects/seen_leads.json
find outreach company_research reports -mindepth 1 ! -name '.gitkeep' ! -name 'README.md' -delete
```

Only with the second explicit yes, also run `rm -f pipeline.csv`. Run `ls` on each folder afterwards to confirm it is empty except for the kept files. The tools treat missing state as empty, so nothing needs recreating; `pipeline.csv` is recreated with its header by the next `/pitch` or `/outcome` when it was deleted.

---

## Step 4: Confirm

```
## Reset complete

### Cleared
- <each file or folder actually changed, with counts>

### Unchanged
- documents/ and everything not listed above

### Next steps
- profile: run /setup to rebuild the seller profile and ICP
- pipeline: run /find to start collecting leads again
```

State anything that failed or was skipped, with the reason.

---

## Rules

1. Nothing is deleted before the user types `yes` to the listed paths.
2. Never touch `documents/`, `tools/`, `tests/`, `.claude/commands/`, `.claude/agents/`, or `settings.json`.
3. Never reset anything not named in the scope shown.
4. Show the do-not-contact count every time `pipeline` is in scope, and delete those rows only after the second explicit yes.
