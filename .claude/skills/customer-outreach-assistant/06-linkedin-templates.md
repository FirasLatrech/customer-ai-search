---
framework_version: 0.1.0
---

# LinkedIn Outreach Templates

**Never automate.** No bots, scrapers, auto-connect or auto-message tools, no browser automation on LinkedIn, no pasting profile data in bulk. Claude drafts text and the user posts it by hand from their own account. LinkedIn's terms prohibit automation, and the account is the user's reputation.

Only use what the person publishes on their profile or posts, and only business-relevant facts (role, company, public posts about work). Do not use personal details (family, health, politics, photos). See `11-compliance.md`.

## Sequence

| Step | When | Goal |
|---|---|---|
| 0. Comment-first warmup | 2 to 7 days before connecting | Be a visible, useful peer |
| 1. Connection note | After warmup, or directly if there is a strong trigger | Get the accept, no pitch |
| 2. Post-accept DM | 1 to 3 days after the accept | Open a conversation with one relevant point |
| 3. Follow-up DM | 5 to 7 days after the DM, once | Add value, polite close |

Stop after step 3 without a reply. Silence is an answer.

## 1. Connection note (under 300 characters)

LinkedIn caps notes at 300 characters on most accounts. Count characters, spaces included, and state the count when presenting.

Structure: one verified shared context or specific observation, one reason to connect, no pitch, no link.

```
Hi [FIRST_NAME], I read your post on [SPECIFIC_TOPIC]. Your point about [DETAIL] matches what I see at [SEGMENT] firms. Would be good to connect.
```

```
Hi [FIRST_NAME], saw [COMPANY] is hiring a [ROLE]. I work with [SEGMENT] teams on [AREA]. Happy to connect and share what I see in the market.
```

Rules:
- No "I'd love to pick your brain", no "I help companies like yours", no pitch in the note.
- A claim about the person is cited (the post, the hire, the talk). If you cannot name it, skip the specific line and say less.
- Connection notes without a note are acceptable when there is nothing real to say. Do not invent a reason.

## 2. Post-accept DM

Send only after they accept. Thank briefly, then one relevant point and one low-friction question. Under 80 words. No attachments, no calendar link, no deck.

```
Thanks for connecting, [FIRST_NAME].

[One grounded observation tied to their role or a trigger]. We [one plain sentence on what you do], for example [PROOF_CLIENT or anonymized segment] [RESULT with metric].

Is [PAIN] something you are looking at this year? If not, no problem.
```

## 3. Follow-up DM (once)

Add value: a short article they would care about from a source you fetched and verified, a benchmark, an observation. Offer the polite exit.

```
[FIRST_NAME], one thing that might be useful: [VALUE, with a verified source]. If [PAIN] ever moves up the list, I am glad to share how [PROOF_CLIENT] handled it. Otherwise, all good.
```

## 0. Comment-first warmup

Goal: get known before asking for anything.

1. Find 1 to 3 recent public posts by the person or their company about a topic where you have real expertise (`01-offer-profile.md`).
2. Draft one comment per post, 20 to 50 words, that adds something: a specific experience, a data point you can cite, a thoughtful question. Never a generic "Great post!", never a pitch, never a link to your site.
3. The user posts the comments, from their own account, spaced over days.
4. Connect after 2 to 3 interactions, or earlier when a trigger makes it timely.

Comment examples (structure):
```
We saw the same thing with [SEGMENT] teams: [SPECIFIC_OBSERVATION]. Curious whether [QUESTION_ABOUT_THEIR_POINT]?
```

```
Useful breakdown. The part about [DETAIL] is where [SPECIFIC_COMMON_PROBLEM] usually shows up. How are you handling [NARROW_QUESTION]?
```

Rules:
- Comment only when you have something true and specific to add. Skip otherwise.
- Do not copy their phrasing back (see `10-echo-traps.md`).
- Do not comment on personal posts.

## Language

Write in the language of the recipient's profile and posts when it is one of the seller's declared languages (`CLAUDE.md`). Notes for French, Arabic, German and Spanish are in the Language section of `03-writing-style.md` (formal address by default, Modern Standard Arabic and right-to-left for formal B2B, brand names kept in Latin script). The 300-character limit counts characters in any script: recount after translating, since French and German often run longer than English. A native-speaker review is recommended for languages marked below "professional" in `CLAUDE.md`.

## Style rules (same as email)

- `03-writing-style.md` banned phrases apply. No em dashes.
- One ask per message.
- Language of the recipient's profile and posts.
- Never imply a prior relationship that does not exist.

## Compliance on LinkedIn

- A LinkedIn message is still direct marketing. Respect "no thanks" immediately: record `do_not_contact` if they ask not to be contacted.
- Do not export or store profile data beyond name, role, company and profile URL (the `contact` fields in `prospects/seen_leads.json`).
- Do not scrape. Read profiles by hand or through a page the user pastes.

## Consistency check with email

Email and LinkedIn drafts for the same lead must not contradict each other: same names, same titles, same proof point, same ask. The LinkedIn note is not a shortened email. It is a lighter first touch.
