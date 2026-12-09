---
framework_version: 0.1.0
---

# Meeting Preparation: Discovery, Demo, Negotiation

`/meeting <company> [discovery|demo|negotiation] [--roleplay]` follows this file. Inputs: `outreach/<dir>/` for the lead (research, emails, notes), `01-offer-profile.md`, `02-ideal-customer-profile.md`, refreshed research per `09-web-research.md`.

A discovery call is for learning, not pitching. The buyer should talk more than 60% of the time.

## Prep pack contents

1. **Snapshot** (5 lines): what they do, size, country, the trigger that started the conversation, who attends (name, role, persona from `02`). Start from the Account map in `outreach/<dir>/research.md`: it names the economic buyer, champion and user, each with a source. Say which of them attend and which are missing.
2. **What changed since the last contact:** refresh research (news, hires, site changes), cited with fetch dates. Anything new goes in `company_research/<domain>.md`.
3. **Hypothesis:** the pain you believe they have, and the evidence. State it as a hypothesis to test, not a fact.
4. **Goal of this meeting** (one outcome: qualified yes/no, agreed next step, trial scoped, proposal requested).
5. **Agenda** (see below).
6. **Questions to ask** (qualification, below).
7. **Likely objections** mapped to `08-objection-handling.md`.
8. **Proof ready to cite** (2 proof points from `01-offer-profile.md`, with metric and source).
9. **Close:** the exact next step to request.

## Discovery call

### Agenda (30 minutes)

| Minutes | Segment | Notes |
|---|---|---|
| 0 to 3 | Opening and agenda | Thank, confirm time, state the plan, ask if it works for them |
| 3 to 18 | Their situation | Open questions, listen, take notes in their words |
| 18 to 23 | Impact and priority | Quantify the pain, find the decision process |
| 23 to 27 | Short fit statement | Two sentences on what you do, tied to what they said |
| 27 to 30 | Next step | Agree something concrete with a date |

Opening line (adapt):
"Thanks for making time. I'd like to spend most of it learning how [PROCESS] works for you, then tell you briefly whether we can help. If it's not a fit I'll say so. Does that work?"

### Qualification questions (BANT / MEDDIC-lite)

Ask in conversation, never as an interrogation. Skip what the research already answers.

| Area | Question examples | What you need |
|---|---|---|
| Situation | "How do you handle [PROCESS] today?" "Who is involved?" | Current workflow, tools |
| Pain (M, I in MEDDIC: metrics, identify pain) | "What happens when [SYMPTOM] occurs?" "How often?" "What does it cost in time or money?" | A number or a concrete consequence |
| Need (BANT: Need) | "What have you tried?" "Why now?" | Trigger, urgency, failed alternatives |
| Authority (BANT, MEDDIC: Economic buyer, Champion) | "Who else needs to be comfortable with a change like this?" "How were similar decisions made last time?" | Decision process and people. Check against the Account map: confirm or correct each role, and fill the missing ones |
| Budget (BANT) | "Is there a budget for this, or would it need to be created?" "What range did you have in mind?" | Whether money exists. Ask only after pain is clear |
| Timeline (BANT) | "When does this need to be solved by?" "What happens if it slips?" | Date and its reason |
| Decision criteria (MEDDIC: Criteria) | "What would a good solution have to do?" | Their evaluation list |
| Competition | "Are you looking at anything else, including doing it internally?" | Alternatives |

Rate each area: confirmed, partial, unknown. Record unknowns as next-step questions.

### What not to do on a discovery call
- Do not demo before you understand the pain.
- Do not state pricing before value is agreed (unless `01` says pricing may be quoted early).
- Do not claim anything not in `01-offer-profile.md`. If asked for something not in the profile, say "I will confirm and come back to you" and write it down.
- Do not talk down competitors. State differences you can prove.

## Demo call

- **Goal:** show how the offer solves the pains they named, not a feature tour.
- **Before:** re-read the discovery notes. Pick the 2 or 3 pains they ranked highest. Prepare the demo path for exactly those.
- **Agenda (30 to 45 minutes):** recap of their situation in their words (3 min), demo of pain 1, 2, 3 each with the question "is this how you would use it?" (20 min), objections and implementation (8 min), next step (5 min).
- **Proof:** one case from `01-offer-profile.md` close to their segment, with its metric.
- **Close:** a trial, a scoped pilot, a proposal, or a meeting with the economic buyer.

## Negotiation call

- **Know before:** their budget signals, the alternatives they named, what you can trade (scope, term, payment schedule), your floor from `01-offer-profile.md`.
- **Never** invent a discount rule, a deadline, or a competitor offer. Anything beyond the pricing in `01` is the user's decision. Flag it and ask.
- Trade, do not give: every concession is exchanged for something (longer term, case study permission, faster signature, referral).
- **Close:** a written proposal with date, scope, price, and the signer.

## After the meeting

- Summary email draft within 24 hours: recap in their words, agreed next step with date, one resource. Under 150 words. Drafted, not sent.
- Update `pipeline.csv` via `/outcome` (`meeting`, `proposal`, `not_now` with `next_date`, `lost`, `do_not_contact`).
- Write confirmed new facts (a metric the buyer shared about themselves, a persona insight, an objection that kept coming up) back to `02-ideal-customer-profile.md`, and new seller-side facts to `01-offer-profile.md`.

## Roleplay protocol (`--roleplay`)

Claude plays the buyer so the user can practice. Claude's buyer facts come only from the lead's cited research and the ICP persona. Claude does not invent facts about the real company, so any company-specific claim in the roleplay is labelled "(from research)" or "(invented for practice)".

1. **Setup.** Ask: which lead or persona, call type (discovery, demo, negotiation), difficulty (friendly, neutral, skeptical), and whether to run live (one question at a time) or as a full transcript at the end.
2. **Brief the buyer.** State in 4 lines who the buyer is, their role, their likely priorities, and their mood. Keep the hidden facts hidden (for example the real budget) until the user asks the right question.
3. **Open the call.** The buyer opens neutrally ("I have about 20 minutes, what is this about?").
4. **Stay in character.** Respond as a busy buyer would. Give short answers to closed questions. Give longer, revealing answers to good open questions. Raise 2 or 3 objections from `08-objection-handling.md` that fit the persona. Interrupt with "how is that different from X?" at least once.
5. **Escalate.** A weak answer gets pushback. A grounded answer with a proof point earns a softer response. Never reward vague claims.
6. **Include a curveball:** a price question too early, "send me info", "we already use X", or a new stakeholder joining.
7. **Close.** The buyer ends with an ambiguous next step ("let me think about it") so the user must ask for a concrete one.
8. **Debrief (out of character).** After each answer in live mode, or at the end in transcript mode, give: what worked, what to sharpen, which proof point or objection response from `08` fits better, and any claim that was not grounded in `01`. Score 1 to 5 on: questions asked, listening, proof use, objection handling, closing the next step.
9. **Save.** Offer to write the debrief to `outreach/<dir>/meeting-notes.md`.

Roleplay never contacts the real prospect and never claims to predict what the real buyer will say.
