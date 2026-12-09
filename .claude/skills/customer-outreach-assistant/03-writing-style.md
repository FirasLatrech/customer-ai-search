---
framework_version: 0.1.0
---

# Writing Style for Outreach

<!-- SETUP: /setup may adjust the voice section to match the sender's past messages in documents/past_outreach/. The rules below stay. -->

## Voice

Write like one competent person writing to another. Plain, short, specific, peer-to-peer. The reader is busy and owes you nothing.

- Short sentences. One idea each. Average under 15 words.
- Concrete nouns and numbers over adjectives. "Cut onboarding from 12 days to 4" beats "dramatically faster onboarding".
- Lead with the reader's situation, not the sender's company.
- Say what you do in one plain sentence. No category jargon.
- Ask for little. One CTA, low friction.
- Write in the prospect's language (see `02-ideal-customer-profile.md`). Do not machine-translate English idioms.
- No flattery. A specific, verified observation is respect; praise is noise.

## Hard rules

1. **No em dashes or en dashes.** Use a period, comma, colon or parentheses.
2. **Cold email body under 120 words** (signature and opt-out line excluded). Count before presenting.
3. **LinkedIn connection note under 300 characters**, spaces included. Count before presenting.
4. **One CTA per message.** A question or a single low-friction offer. No "call or reply or visit my site".
5. **Every claim about the seller traces to `01-offer-profile.md`, `CLAUDE.md` or `documents/`.** Never invent a metric, client, award or case study. If a claim is not grounded, remove it.
6. **Every claim about the prospect traces to a cited source** (`09-web-research.md`). If it cannot be verified, drop it.
7. **No false urgency, no fake familiarity.** No "Re:" or "Fwd:" subjects, no "following up on our conversation" when there was none, no countdowns, no "last chance".
8. **No attachments or tracking-heavy links in a first cold email.** At most one plain link, and only when the user wants it.
9. **Opt-out line in every cold email** (see `05-email-templates.md` and `11-compliance.md`).
10. **Subject lines:** lowercase, under 6 words, no clickbait (see `05-email-templates.md`).

## Banned phrases

Remove on sight. If one appears in a draft, rewrite the sentence from facts.

| Category | Banned |
|---|---|
| Throat-clearing | "I hope this email finds you well", "I hope you are doing well", "My name is X and I am the Y of Z", "I wanted to reach out", "I came across your company", "I'm reaching out because" |
| Fake casual | "quick question", "quick call", "just checking in", "touching base", "circle back", "bumping this", "pick your brain" |
| Buzzwords | "synergy", "game-changer", "game-changing", "revolutionary", "cutting-edge", "best-in-class", "world-class", "innovative solution", "next-level", "leverage", "unlock", "empower", "seamless", "robust", "holistic", "turnkey", "end-to-end solution", "move the needle", "low-hanging fruit", "10x" |
| Pressure | "limited time", "act now", "don't miss out", "last chance", "before it's too late", "only X spots left" |
| Deception | Subjects starting with "Re:" or "Fwd:", "as per our conversation", "as discussed", "per my last email" when no prior contact exists |
| Hollow asks | "Would you be open to a quick chat?", "Do you have 15 minutes this week?" as the only content, "Let me know if you're interested" |
| Flattery | "I'm a big fan", "impressive work", "love what you're doing", "I was blown away" |
| Filler | "I'd love to", "I'd be happy to", "just wanted to", "as you may know", "needless to say", "in today's fast-paced world" |
| AI tells | "delve", "in the realm of", "it's not just X, it's Y", "navigate the landscape", "tapestry", "testament to", "pivotal", "crucial" |

## Structure of a good message

1. **Why you, specifically** (one sentence, a verified signal about them).
2. **The likely pain** (one sentence, stated as a hypothesis, not a fact about them).
3. **What you did for someone similar** (one sentence, grounded proof with a metric).
4. **The ask** (one sentence, low friction).

Four sentences is a complete email. Do not pad to reach the word limit.

## Low-friction CTAs

Good:
- "Worth a look at how [PROOF_CLIENT] did it?"
- "Is [PAIN] on your list this quarter?"
- "Want me to send the 1-page example?"
- "Who owns [FUNCTION] at [COMPANY]? Happy to write to them instead."

Weak or banned:
- "Let's hop on a call" with a calendar link in a first message
- Two asks in one message
- "Let me know your thoughts"
- A demo request before any shared context

## Tone calibration

| Reader | Adjust |
|---|---|
| Founder or owner, under 50 people | Direct, informal, first name, 3 sentences |
| Department head at a mid-size firm | Slightly more formal, name the function-level pain and a metric |
| Enterprise manager | Formal register, reference the team or process, shorter ask, expect a referral to a colleague |
| Regions with formal business norms (check the language) | Use formal address (for example "vous", "Sie", "usted", and formal Arabic register) unless the prospect's own writing is informal |

## Language

Draft in the prospect's business language when it is one of the seller's declared languages (`CLAUDE.md` Languages, and the table in `02-ideal-customer-profile.md`). Otherwise use the seller's Outreach language. Never machine-translate English idioms or banned-phrase equivalents.

| Language | Notes |
|---|---|
| French | `vous` by default. Greeting "Bonjour Madame/Monsieur <Nom>" when the name and gender are known, "Bonjour <Prénom> <Nom>" when not. Shorter subject lines (3 to 5 words). Sign off "Cordialement". |
| Arabic | Modern Standard Arabic for formal B2B. Right-to-left: check the text renders correctly. Keep brand and product names in Latin script. In Tunisia, Morocco and Algeria French is often the business language: check the prospect's site and write in what it uses. |
| German | `Sie`, "Sehr geehrte Frau/Sehr geehrter Herr <Nachname>". Impressum-style sender identity in the signature (company legal name, address, register number when `CLAUDE.md` has them). |
| Spanish | `usted` for first contact, "Estimado/a <Nombre>". Move to `tú` only if the prospect does. |

Word limits (120 words, 300 characters) apply in every language. A native-speaker review is recommended before sending in any language marked below "professional" in `CLAUDE.md`.

## Send-ready rubric

Score every draft 1 to 5 on each row. The drafter scores first, the reviewer scores independently, and the lower score counts.

| Criterion | 5 | 3 | 1 |
|---|---|---|---|
| Relevance | A specific, verified, recent (under 90 days) signal about this company | A true but generic signal, or older than 90 days | No signal, or unverified |
| Specificity | A concrete outcome or number from `01-offer-profile.md` tied to their situation | A real proof point with no number, or loosely tied | Vague promise |
| Brevity | Under the word limits, no filler sentence | At the limit | Over the limit |
| Ask | One low-friction CTA | CTA present but heavy or slightly vague | None, or two asks |
| Tone | Peer to peer, no hype, no flattery, no banned phrase | One weak phrase | Salesy or fake-casual |
| Compliance | Opt-out line and sender identity present, nothing misleading | One small gap that is easy to fix | Missing opt-out or identity |

**A draft ships only when every score is 4 or higher.** Any score of 3 or lower: revise that row and rescore. After two revision rounds, show the user the table with the remaining low scores and let them decide. Present scores as a table with a one-line reason per row and the minimum shown.

## Self-check before presenting any draft

- Word and character counts stated.
- Zero banned phrases, zero dashes of the em or en kind.
- Every sentence either states a cited fact, a grounded proof point, or the ask.
- Read it aloud: would a peer send this to a peer?
- `10-echo-traps.md` and `11-compliance.md` checks run.
