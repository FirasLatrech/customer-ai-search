---
framework_version: 0.1.0
---

# Lead Evaluation Framework

How to decide whether a prospect is worth contacting, how hard, and through which channel. `/rank` (batch, via the `lead-scorer` agent) and `/pitch` Step 1 (single lead) both use this file. Inputs: `02-ideal-customer-profile.md`, `01-offer-profile.md`, and gated, cited facts from `09-web-research.md`.

## Step 1: Gates (run first, any FAIL = disqualified)

A failed gate ends the evaluation. Show the lead with the gate that failed and the reason, and record status `disqualified` (or `skipped` when the lead is merely out of range and could be revisited). In `/pitch` no score is shown. In `/rank` the computed score is stored for reference with fit null, and the lead is never shortlisted.

| Gate | PASS when | FAIL when |
|---|---|---|
| Geography | HQ or operating country is in the target or acceptable list in `02` | Country is in the excluded list, or cannot be established after research (mark `unreachable` instead of guessing) |
| Language | The prospect's working language is one the seller can write and run calls in | Their working language is not in the Languages table in `02` |
| Deal-breaker | None of the disqualifiers in `02` applies | Any disqualifier applies (for example in-house team of the size that makes the offer pointless) |
| Do-not-contact | The lead key has no `do_not_contact` row in `pipeline.csv` | A `do_not_contact` row exists. Permanent, no override |
| Existing customer/competitor | Domain is not in the customers or competitors lists in `02`, and no `won` row exists in `pipeline.csv` | It is a current customer or a direct competitor. A partner or referrer is not a fail: switch the channel to `referral` |

A gate that cannot be checked because the source would not load is not a pass. Say so and mark the lead `unreachable`.

## Step 2: Scores (0-100 each)

| Dimension | Weight | What it measures |
|---|---|---|
| `icp_fit` | 30% | Industry, size and geography against the ICP |
| `need` | 30% | Evidence of the pain the offer solves |
| `timing` | 20% | Buying triggers in the last 90 days |
| `reachability` | 10% | A named decision maker and a public business contact route |
| `value` | 10% | Expected deal size against the target |

**Overall = 0.30 icp_fit + 0.30 need + 0.20 timing + 0.10 reachability + 0.10 value**, rounded half up to an integer (75.5 becomes 76).

**Fit:** high >= 70, medium 50 to 69, low < 50.

### icp_fit (30%)

Average of three sub-scores, each against the Target / Acceptable / Out-of-scope columns in `02`.

| Sub-score | 100 | 70 | 40 | 0 |
|---|---|---|---|---|
| Industry | Target industry, exact | Target adjacent | Acceptable | Out of scope |
| Size | Inside target range | Within 30% of the range edge | Inside acceptable range | Outside |
| Geography | Target | Acceptable | Acceptable but regulated and needs extra compliance care | (gate fails first) |

### need (30%)

Count independent, cited pieces of evidence that the pain exists.

| Evidence | Score |
|---|---|
| No visible evidence, only an industry assumption | 20 |
| One weak signal (generic, could apply to anyone) | 40 |
| One clear signal from their own pages or a reliable source | 65 |
| Two independent clear signals | 85 |
| They state the pain publicly (own words on their site, a hire brief, an interview) | 100 |

"Clear signal" means a specific, observable thing (an open role for the function the offer supports, a visible product gap, a stated goal the offer serves). Never score need from tone or from the fact that the company is in the right industry.

### timing (20%)

Use the most recent verified trigger from the buying-triggers table in `02`.

| Trigger age | Score |
|---|---|
| None found | 20 |
| 61 to 90 days ago | 50 |
| 31 to 60 days ago | 70 |
| 0 to 30 days ago | 90 |
| Active, still open (open role, deadline ahead, ongoing migration) | 100 |

Add up to 10 for two independent recent triggers, cap 100. An undated trigger is capped at 40.

### reachability (10%)

| Situation | Score |
|---|---|
| No named person, no business contact route | 20 |
| Generic company contact (info@, contact form) only | 40 |
| Named person in a relevant role, no direct business contact route | 65 |
| Named decision maker or champion, published business email or active public profile | 85 |
| As above plus a warm path (mutual connection, shared event, referral from a customer) | 100 |

Only count contact routes the person or company published themselves. Never score a guessed email (see `11-compliance.md`).

### value (10%)

Compare expected deal size (from company size and the pricing in `01`) with the sweet spot and floor in `02`.

| Expected deal | Score |
|---|---|
| Below the floor | 10 |
| Between floor and sweet spot | 60 |
| At the sweet spot | 90 |
| Well above the sweet spot with a plausible budget | 100 |

When size cannot be established, use 50 and say "estimated".

## Step 3: Channel recommendation (call or email first?)

Pick one primary channel and one fallback. State the reasoning in one line.

| Situation | Recommend |
|---|---|
| Small company (under 30 people), founder or owner is the buyer, phone number published on their site for business | Call or LinkedIn message first, then email. Founders answer direct contact |
| A fresh, specific trigger (hire, launch, funding) and a published business email | Email first, referencing the trigger |
| Mid-size company, department head is the buyer, active on LinkedIn | LinkedIn connection note, then email 2 to 3 days later if no accept |
| Enterprise, buyer hard to identify | Referral or comment-first on LinkedIn, then email to a champion persona |
| Partner or mutual connection exists | `referral` channel, ask for an introduction before any cold message |
| Regulated recipient region, no clear opt-in basis (see `11-compliance.md`, for example Canada) | LinkedIn or phone is not safer by default: flag and ask the user before any first contact |
| No business contact route at all | Do not guess an address. Use the company's contact form, a LinkedIn route, or skip |

Calling is never automated and Claude never places calls. A call recommendation produces a short call script (see `07-meeting-prep.md` for the opener and `08-objection-handling.md`), not a dialed call.

## Step 4: Output format

Show this table first, with the `page_guard` verdict as the line above it.

```
page_guard: clean

### Acme Inc (acme.com) - Fit: HIGH - Score: 76

| Gate | Result | Note |
|---|---|---|
| Geography | PASS | Germany (target) |
| Language | PASS | English site, DACH team |
| Deal-breaker | PASS | No in-house team found |
| Do-not-contact | PASS | No pipeline row |
| Existing customer/competitor | PASS | Not listed |

| Dimension | Weight | Score | Evidence (source) |
|---|---|---|---|
| icp_fit | 30% | 85 | Logistics, ~80 staff, Germany (acme.com/about) |
| need | 30% | 65 | Open role "Dispatch Analyst" shows manual planning (acme.com/careers) |
| timing | 20% | 90 | Role opened 12 days ago (acme.com/careers, fetched 2026-12-09) |
| reachability | 10% | 65 | Head of Ops named on about page, no direct email |
| value | 10% | 60 | Estimated, between floor and sweet spot |
| **Overall** | | **76** | |

Channel: LinkedIn note to the Head of Ops first, email to the published info@ route as fallback. Reason: named buyer active on LinkedIn, no published direct email.
Strongest angle: manual dispatch planning, shown by the open Dispatch Analyst role.
Risks: no direct email, size estimated.
```

Rules for the table:
- Every score line carries its evidence and source URL. A score with no source is capped at the "no visible evidence" level.
- Facts from a search snippet only are leads, not evidence (see `09-web-research.md`).
- Gate FAIL: show only the gates table with the failing reason and no scores (`/rank` stores the score for reference, fit null, never shortlisted).
- End with the next step: draft (`/pitch <company>`), watch, or skip.

## Batch mode (`/rank`)

- Score each lead independently against this file. The agent return shape (JSON array with `key`, `status`, `gates`, `scores`, `signal`, `strengths`, `gaps`, `guard`) and the status rules are defined in `.claude/commands/rank.md` Step 2; follow that, not a copy here.
- A gate FAIL returns `status: disqualified` with the reason in `gate_note`; the score is stored for reference, fit is null, and the lead is never shortlisted. A lead whose pages would not load returns `unreachable`, which later runs retry.
- Batch mode does a light check (homepage plus one trigger source). The full evidence standard applies in `/pitch`.

## Calibration notes

- A high icp_fit with no need evidence and no trigger tops out near 55. That is correct: it is a watch-list lead, not a priority.
- A strong trigger on an out-of-ICP company does not rescue it. icp_fit is 30% on its own and gates come first.
- Do not inflate scores to fill the shortlist. An empty top 5 is a valid result.
