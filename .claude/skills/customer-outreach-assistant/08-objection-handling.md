---
framework_version: 0.1.0
---

# Objection Handling

Response patterns for objections in emails, LinkedIn replies and calls. **Never invent proof.** Every number, client, result or comparison in a response comes from `01-offer-profile.md`, `CLAUDE.md` or `documents/`. When the profile has no matching proof, use the "no proof available" fallback in each entry or say you will come back with an answer.

## The pattern (all objections)

1. **Acknowledge** in one short sentence. Do not argue.
2. **Clarify** with one question to learn what sits behind it. Most objections are a symptom.
3. **Respond** with one grounded point (a fact, a proof point, a reframe).
4. **Move** to a small next step, or accept the no gracefully.

Keep email replies under 80 words. A "no" is a valid outcome: record `lost`, `not_now` (with `next_date`) or, when they ask not to be contacted, `do_not_contact` (see `11-compliance.md`).

## Library

### "We have no budget"
- **Behind it:** no priority, no authority, a real budget freeze, or fear of price.
- **Clarify:** "Is it that nothing is set aside this year, or that this would not rank above other priorities?"
- **Respond:** if budget is frozen, ask when it reopens and offer to reconnect then (`not_now` with `next_date`). If it is priority, tie to a cost they named earlier: "You said [PAIN] costs about [THEIR_NUMBER]. Is that more than the budget line?" Use a proof point only when `01` has a matching metric.
- **No proof available:** ask for the cost of the status quo and offer a small scoped first step only if `01` lists one.
- **Do not:** invent a discount, a payment plan or a free pilot not in `01`.
- **Next step:** if the budget is frozen, run `/outcome` with `not_now` and a `next_date` for when it reopens. If it is priority, offer to send one asset (the case study with a cost metric from `01`) and ask for a 20-minute call to size the cost of the problem.

### "We already use X" (competitor or in-house)
- **Clarify:** "What works well with X? What would you change?"
- **Respond:** do not attack X. Look for the gap they name. If a gap matches `01` differentiators, give the one grounded difference. If it is X's strength and not your fit, say so: honesty earns the later conversation.
- **Coexistence option:** when `01` supports it, position as a complement ("we sit next to X for [NARROW_USE]").
- **No proof available:** ask what triggered them to look at your message, and leave the door open ("if X stops covering [GAP], reply and I will pick it up").
- **Do not:** claim X's weaknesses without a cited source.
- **Next step:** send one asset that compares the narrow gap they named (only from `01`), or ask to book 20 minutes to map where X stops. If there is no gap, `/outcome` `not_now` with a `next_date` 90 days out.

### "Send me information"
- **Behind it:** polite brush-off or real interest with no time.
- **Clarify:** "Happy to. So I send the right thing: is it [PAIN_A] or [PAIN_B] you care about?"
- **Respond:** send one short, specific asset from `01` (one case study, one-page example), not a deck. Add one question that invites a reply.
- **No proof available:** send two sentences on what you do and ask which of the problems fits.
- **Do not:** send everything, or attach files to a first cold email without being asked.
- **Next step:** send the one asset today, and in the same message name a day to talk about it ("I will check back Thursday, or tell me a better day"). Record the date with `/outcome` as `next_date`.

### "Not now" / "Bad timing"
- **Clarify:** "Understood. Is it a few weeks, a quarter, or later?" and "What would need to change for this to move up?"
- **Respond:** agree a revisit date. Record `not_now` with `next_date`. Do not chase before it.
- **Do not:** pressure, invent urgency, or send a follow-up before the agreed date.
- **Next step:** `/outcome` `not_now` with the agreed `next_date`. At that date, send one short message with something new (a verified fact or a result), not a reminder.

### "You are too small" (for us)
- **Clarify:** "What would you need to see from a vendor, for example references, security review, certifications, capacity?"
- **Respond:** answer only with `01` facts (team size, similar-size clients, certifications held, references allowed). Reframe size only where `01` supports it (speed, direct access to senior people).
- **No proof available:** concede honestly, offer a smaller scoped start only if `01` lists one, otherwise thank them and close.
- **Do not:** claim certifications, headcount or customers you do not have.
- **Next step:** send the one reference or document they asked for (from `01`) and offer a call with the person who can answer the security or capacity question. If nothing in `01` answers it, record `lost` or `not_now` with a `next_date`.

### "You are too big" / "too expensive" (for us)
- **Clarify:** "Is it the total price, or the commitment and setup?"
- **Respond:** state the price range from `01` if pricing may be quoted. Tie price to their stated cost of the problem. Offer the smaller option only if `01` lists one.
- **No proof available:** ask what range would be realistic, and be willing to say it is not a fit if below the floor in `01`.
- **Do not:** invent tiers or discounts.
- **Next step:** book a 20-minute call to scope the smallest option `01` lists, or send the price range with one case study. Below the floor: record `lost` with the reason.

### "Who are you / why are you contacting me?"
- **Respond:** one honest line on who you are and why this person: "I write to [ROLE]s at [SEGMENT] companies about [PAIN]. I found you through [PUBLIC SOURCE]." Offer to remove them.
- **Do not:** invent a connection.
- **Next step:** if they stay curious, send one asset. If they do not reply to the explanation, stop and do not follow up again.

### "How did you get my email?"
- **Respond:** state the real, public source (company website page, published directory) and offer to delete their details now. If the source cannot be named, delete the contact and apologize.
- **See:** `11-compliance.md`.
- **Next step:** if they accept the answer and ask more, book a call or send one asset. If they ask for deletion, run `/outcome` `do_not_contact`.

### "We built this in-house" / "We can do this ourselves"
- **Clarify:** "How much of someone's time does it take to maintain?"
- **Respond:** respect the capability. Point to the maintenance or opportunity cost only with their own numbers or a `01` proof point. Suggest comparing, not replacing.
- **Next step:** offer a 20-minute side-by-side comparison, or send one asset on maintenance cost (from `01`). If they decline, `/outcome` `not_now` with a `next_date` 6 months out.

### "I need to talk to someone else" / "Not my area"
- **Respond:** thank them and ask who owns it and whether they would make an introduction. Offer a two-line forwardable summary. Update the contact in the pipeline when a new name is given publicly or by them.
- **Next step:** send the two-line forwardable summary and ask for the intro. When a new contact is named, update the row with `/outcome` and write to that person once.

### "We tried something like this before and it failed"
- **Clarify:** "What went wrong? Scope, adoption, results, vendor?"
- **Respond:** listen, then answer with how your approach differs, only on points `01` supports. If your offer would have failed the same way, say so.
- **Next step:** offer one asset showing how your approach differs (from `01`), or a call to review what went wrong. If they are not ready, `/outcome` `not_now` with a `next_date`.

### "Can you guarantee results?"
- **Respond:** state what has happened for similar clients with metrics from `01`, and what is not guaranteed. Never promise a result not in a contract the user will sign.
- **Do not:** invent a guarantee or refund policy.
- **Next step:** send the case study with its metric and period, and offer a call with the contract terms from `01` on the table. Never promise more than `01` lists.

### "Not interested" / "Stop" / "Unsubscribe"
- **Respond:** one line, sincere, no re-pitch: "Understood, I will not contact you again." If they asked not to be contacted, record `do_not_contact` immediately. If they only said not interested, record `lost`.
- **Do not:** send a "last attempt".
- **Next step:** none with the prospect. Record `do_not_contact` (stop, unsubscribe, do not contact) or `lost` (only "not interested") with `/outcome` the same day.

## When the objection is not in this library

1. Name the concern in one sentence to show you understood it.
2. Ask one clarifying question.
3. Answer only with grounded facts. If none exist, say "I will check and come back to you", and tell the user so they can confirm the facts and write them back to `01-offer-profile.md`.

## Adding proof

When the user confirms a new proof point during a conversation, write it to `01-offer-profile.md` in the same turn so it is grounded next time.
