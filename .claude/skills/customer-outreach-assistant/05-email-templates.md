---
framework_version: 0.1.0
---

# Cold Email Templates

Structures, not scripts. Fill every bracket from a cited prospect fact (`09-web-research.md`) or a grounded proof point (`01-offer-profile.md`). Follow `03-writing-style.md`: body under 120 words, one CTA, no banned phrases, no em dashes. Every cold email ends with an opt-out line (see below) and the sender identity from `01`.

## Choosing a structure

| Situation | Use |
|---|---|
| A fresh, verified, public event at the prospect (hire, launch, funding, expansion) | A. Trigger-based |
| No trigger, but a visible gap or a pain typical for the persona | B. Problem-first |
| You have a close, nameable or anonymized proof point in their segment | C. Peer proof |
| A mutual contact, customer or partner can vouch | D. Referral ask |

## A. Trigger-based

```
Subject options (pick one):
1. [trigger noun] at [company]
2. [role] hire at [company]
3. after the [event]

Hi [FIRST_NAME],

[Verified trigger, one sentence, with the specific detail]. [Why that usually creates PAIN, one sentence, as a hypothesis].

[PROOF_CLIENT or anonymized segment] had the same situation and [RESULT with metric and timeframe].

[CTA, one low-friction question]

[SENDER_NAME]
[SIGNATURE]
[OPT_OUT_LINE]
```

Worked example (fictional: Kestrel Routing and Bluefin Cargo SARL do not exist, and every fact and number is invented for illustration):
```
Subject options:
1. dispatch analyst at bluefin cargo
2. route planning at bluefin cargo
3. after the second depot

Hello Ms Haddad,

Bluefin Cargo's careers page lists a Dispatch Analyst role, posted on 2 December. Teams hiring for that usually still plan routes by hand.

A 60-truck carrier in our case file cut daily planning from 5 hours to 1 within two months of using Kestrel Routing.

Is route planning on your list this quarter?

Amira Test
Account Lead, Kestrel Routing
kestrel.example
If this is not relevant, tell me and I will not write again. I found your details on the Bluefin Cargo careers page.
```
Body: 53 words.

## B. Problem-first

```
Subject options:
1. [pain noun phrase]
2. [process] at [company]
3. [metric] question

Hi [FIRST_NAME],

Most [PERSONA_TITLE_PLURAL] I talk to at [SEGMENT] companies lose [QUANTIFIED_PAIN or concrete symptom] on [PROCESS].

I noticed [verified, cited observation about their company that suggests the same], so I am guessing it applies to you.

We [one plain sentence on what you do and the result, grounded]. [CTA]

[SENDER_NAME]
[SIGNATURE]
[OPT_OUT_LINE]
```

Rules: the pain statement must be true across the segment and grounded in the offer profile or a cited source. The observation about the prospect is mandatory. Without it this is a template blast, and it should not be sent.

Worked example (fictional, all facts invented):
```
Subject options:
1. empty return trips
2. return loads at bluefin cargo
3. backhaul question

Hello Ms Haddad,

Most dispatch managers at regional carriers tell us about 20% of kilometres run empty on return trips, because loads are matched by phone after the truck has left.

Bluefin Cargo's site shows two depots and a shared fleet, so I am guessing the same applies to you.

Kestrel Routing matches return loads before departure. Does that gap exist at Bluefin?

Amira Test
Account Lead, Kestrel Routing
kestrel.example
Not the right person or not interested? Reply "no" and I will remove you.
```
Body: 60 words.

## C. Peer proof

```
Subject options:
1. how [similar company type] fixed [pain]
2. [metric] at [segment] firms
3. [proof client] result

Hi [FIRST_NAME],

[PROOF_CLIENT or "a [size] [industry] company in [region]"] was dealing with [PAIN]. We [ACTION]. Result: [METRIC] in [TIMEFRAME].

[Why that is relevant to them, one verified fact about their company that matches the situation].

[CTA, for example "Want the one-page write-up?"]

[SENDER_NAME]
[SIGNATURE]
[OPT_OUT_LINE]
```

Rules: name the client only when `01-offer-profile.md` says "May name client? yes". Otherwise anonymize by segment and size. Never inflate or round up a metric.

Worked example (fictional, all facts invented):
```
Subject options:
1. late deliveries at 40-truck carriers
2. 94% on-time at regional firms
3. a carrier result

Hello Ms Haddad,

A 40-truck carrier in Lyon was missing delivery windows on one delivery in five. We replaced its manual dispatch sheet with Kestrel Routing. Result: 94% on-time within three months.

Bluefin Cargo runs a similar fleet size and, per its news page, opened a second depot in November. That is usually when manual dispatch breaks.

Want the one-page write-up?

Amira Test
Account Lead, Kestrel Routing
kestrel.example
Reply "unsubscribe" and I will delete your details.
```
Body: 58 words.

## D. Referral ask

```
Subject options:
1. intro to [function] at [company]
2. who owns [function] at [company]
3. [mutual contact name] suggested you

Hi [FIRST_NAME],

[MUTUAL_CONTACT] [relationship, only if true and the user confirmed permission to mention them] suggested I write to you about [TOPIC].

[One sentence on the pain and one on proof].

[CTA, for example "Are you the right person, or should I write to someone else?"]

[SENDER_NAME]
[SIGNATURE]
[OPT_OUT_LINE]
```

Rules: never name-drop without the mutual contact's permission. Never imply an endorsement that was not given. When no real mutual contact exists, use the "who owns [function]" variant to ask for the right person, without claiming a connection.

Worked example (fictional, all facts invented, and the mutual contact agreed to be named):
```
Subject options:
1. dispatch intro at bluefin cargo
2. who owns dispatch at bluefin
3. suggested by omar benali

Hello Mr Karim,

Omar Benali at Fjord Logistics (fictional) suggested I write to you about route planning at Bluefin Cargo.

His team cut daily planning time from 4 hours to 1 using Kestrel Routing, and he thought Bluefin's new second depot might face the same load.

Are you the right person, or should I write to someone else?

Amira Test
Account Lead, Kestrel Routing
kestrel.example
If this is not relevant, tell me and I will not write again.
```
Body: 55 words.

## Language

Write in the prospect's business language when it is one of the seller's declared languages (`CLAUDE.md`); see the Language section in `03-writing-style.md` for the notes on French, Arabic, German and Spanish. Translate the structure, not the words: rebuild each sentence the way a native writer would, and translate the opt-out line too. Subject lines in French stay shorter than the English 6-word limit suggests (3 to 5 words). Arabic emails are right-to-left with brand and product names kept in Latin script. A native-speaker review is recommended for languages marked below "professional" in `CLAUDE.md`.

## Subject line rules

- Offer **3 options** per email, different angles.
- **Lowercase**, **under 6 words**, no trailing punctuation.
- Specific noun from their world (a role, a product, an event), not a promise.
- No clickbait ("you won't believe", "urgent", "important", "opportunity"), no emojis, no ALL CAPS, no question marks as bait, no "Re:" or "Fwd:", no fake internal-sounding subjects ("invoice", "meeting notes").
- Do not put the prospect's company name plus "partnership" or "collaboration". These read as spam.

## Follow-up sequence

Two follow-ups after the first email, never more automatically. Each adds new value. "Just checking in" is banned. All follow-ups stay in the same thread, with the original subject, and the sender sends them manually.

| # | When | Content | Length |
|---|---|---|---|
| 1 | 4 to 5 business days after the first email (default 5, `/outcome followup`) | One new piece of value: a relevant fact, a short example, a one-line insight about their situation, or a second proof point. Re-state the ask in different words | Under 80 words |
| 2 | 5 to 7 business days after follow-up 1 | A polite close: acknowledge they are busy, make it easy to say no, offer a time-bound way back ("if this becomes relevant later, reply here"), optionally ask for the right person | Under 60 words |

Follow-up 1 example:
```
Hi [FIRST_NAME],

One more detail that might help: [NEW_VALUE, grounded: a result, a short example, a published fact about their sector]. [PROOF_CLIENT] saw [METRIC] from that step alone.

Should I send the one-page version?

[SENDER_NAME]
[OPT_OUT_LINE]
```

Follow-up 2 (close) example:
```
Hi [FIRST_NAME],

I will stop writing here so I do not clutter your inbox. If [PAIN] becomes a priority later, reply to this thread and I will pick it up. If someone else owns this, I am happy to be pointed their way.

[SENDER_NAME]
[OPT_OUT_LINE]
```

After the close, the pipeline status becomes `no_response` once 30 days pass with no reply (see `/outcome stale`). Stop or unsubscribe is always `do_not_contact`. A plain "not interested" without asking to stop is `lost` or `not_now` with a `next_date`.

## Opt-out line examples

Pick one, plain and visible, not in tiny type. It must really be honored (see `11-compliance.md`).

- "If this is not relevant, tell me and I will not write again."
- "Not the right person or not interested? Reply 'no' and I will remove you."
- "I am writing because of your role at [COMPANY]. Reply 'stop' and I will not contact you again."
- "Don't want emails like this? Reply 'unsubscribe' and I will delete your details."

For the EU or UK, also add where you got the contact from when it is a business address ("I found your details on [company website page]"). For CAN-SPAM, the sender identity and physical address from `01-offer-profile.md` go in the signature.

## Word count and review

Before presenting:
- Body word count (target 60 to 110, hard limit 120).
- Subject options listed with word counts.
- Banned phrase scan, dash scan.
- Echo-trap table from `10-echo-traps.md`.
- Compliance line check from `11-compliance.md`.
