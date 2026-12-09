# Research: Bluefin Cargo SARL (fictional example)

All names fictional. Every URL below is a fictional example on example.com. Fetch date: 2026-12-09.

## Snapshot

- **What they do:** Road freight forwarding between Sfax and the rest of Tunisia, with export lanes to Libya.
- **Size:** about 80 employees, about 55 trucks (company about page).
- **Location:** Sfax, Tunisia. Working language: French.
- **Fit:** high. Passes all gates. Score 93 (icp_fit 100, need 85, timing 100, reachability 85, value 90), computed with the step tables in `04-lead-evaluation.md`: 0.3 x 100 + 0.3 x 85 + 0.2 x 100 + 0.1 x 85 + 0.1 x 90 = 93.0. Reasons: target industry, size and country (icp_fit 100); two independent clear signals, the new lane and the job ad (need 85); the dispatcher role is still open (timing 100); a named Operations Director with a public profile and no published email (reachability 85); an estimated 18,000 TND per year, inside the sweet spot (value 90).

## Signals

| # | Signal | Date | Source |
|---|---|---|---|
| 1 | Opened a Sfax to Sousse lane, second depot planned | 2026-10-14 | https://bluefincargo.example.com/news/sousse-lane |
| 2 | Hiring a second dispatcher, job ad asks for Excel planning skills | 2026-11-20 | https://bluefincargo.example.com/careers/dispatcher |
| 3 | Fleet of about 55 trucks | undated | https://bluefincargo.example.com/about |
| 4 | Operations Director named on the team page | undated | https://bluefincargo.example.com/team |

Hypothesis, to test on a call: planning is done by hand, the second lane doubled the number of daily decisions, and the new dispatcher is the company's answer. Software may be a better answer, or a complement.

## Account map

| Role | Name | Title | Public profile URL | Source |
|---|---|---|---|---|
| Economic buyer | Karim Ben Salah | Managing Director | not published | https://bluefincargo.example.com/team |
| Champion | Amel Trabelsi | Operations Director | https://example.com/in/amel-trabelsi | https://bluefincargo.example.com/team |
| User | not published | Head Dispatcher | not published | Job ad implies the role, name not published. Do not use the name in outreach. |

Primary contact: Amel Trabelsi. Reason: she owns the function and can bring in the managing director.

## Verification table

| Claim used in outreach | Verified how | Source | Status |
|---|---|---|---|
| Sousse lane announced in October | Read the news page, found a second mention in the press | https://example.com/press/bluefin-sousse | Verified |
| Second dispatcher role open | Read the careers page, ad still live on 2026-12-09 | https://bluefincargo.example.com/careers/dispatcher | Verified |
| Amel Trabelsi is Operations Director | Team page and her public profile agree | https://example.com/in/amel-trabelsi | Verified |
| About 55 trucks | Company page only | https://bluefincargo.example.com/about | Single source. Not used in outreach |
| Planning is done in Excel | Inferred from the job ad | https://bluefincargo.example.com/careers/dispatcher | Hypothesis. Worded as a question, not a fact |

## Echo trap check

The prospect's site describes its service as "door to door reliability". None of that wording appears in the drafts.

## Compliance

- Business contact data only, published by the company. No personal email guessed.
- Tunisian company, no EU data subject. No lawful basis note required. Opt-out line and sender identity included.
- Do-not-contact check against `pipeline.csv`: no match.
