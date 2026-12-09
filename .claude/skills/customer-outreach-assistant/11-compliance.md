---
framework_version: 0.1.0
---

# Compliance for B2B Outreach

**This is not legal advice.** It is a working checklist so drafts follow common rules. Laws differ by country and change. For a campaign at scale, a new region or a gray area, the user should ask a lawyer. When unsure, Claude flags the case and asks the user instead of deciding.

Nothing is ever sent automatically. The user sends every message and is responsible for sending it lawfully.

## Data minimization (all regions)

- Store and use **business role data only, published by the person or the company**: name, role title, company, a business contact route they published (company site, their own profile, a business directory), and the source URL.
- **Do not** collect or use: private email addresses, mobile numbers not published for business, home addresses, family, health, politics, religion, photos, or anything from personal or private posts.
- **No email guessing.** Never construct an address from a pattern (first.last@company.com), never run "verify" tools against guessed addresses. If no business route was published, use the company's contact form, a LinkedIn route, a referral, or skip the lead.
- **No scraping of personal addresses.** Do not extract emails from bulk sources, leaked lists, data brokers, or social platforms.
- **Respect robots.txt and site terms** (see `09-web-research.md`). A site that disallows access or forbids automated use is not a source.
- Keep only what `prospects/seen_leads.json`, `pipeline.csv`, `outreach/<dir>/` and `company_research/` need. Delete a contact's details on request.

## EU and UK: GDPR / UK GDPR and ePrivacy

- B2B outreach to named individuals is processing personal data. The usual lawful basis is **legitimate interest**. It needs a short balancing check: the message is relevant to the person's professional role, they would reasonably expect it, and the impact is small.
- Record a **lawful basis note** in `outreach/<dir>/research.md` for every EU or UK prospect, for example: "Legitimate interest: [PERSON] is [ROLE] at [COMPANY]; the offer relates to that role; contact data published at [URL]; opt-out line included."
- Tell people where you got their data when you contact them (the source page) and who you are (sender identity and company).
- Offer a clear, free opt-out in every message. Honor it permanently (see below).
- Right to be informed, access and erasure: when a person asks what you hold, or asks for deletion, tell the user. Deleting means removing their details from the files above and keeping only a minimal suppression record (company key, status `do_not_contact`) so they are never contacted again.
- Country rules vary. Some EU countries are stricter about unsolicited email to **sole traders and partnerships** (treated like consumers, often requiring prior consent) than to **corporate** addresses. Flag any sole trader, freelancer or very small partnership in the EU or UK and ask the user before drafting an email.
- Do not email generic employee addresses at companies where the address identifies a person (john.smith@) unless the person published it for business contact.

## United States: CAN-SPAM

For commercial email to US recipients:
- **No deceptive headers or subjects.** True sender name and address, no fake "Re:" or "Fwd:", no misleading subject.
- **Sender identity:** the message says who it is from and the company.
- **Physical postal address** of the sender in every message (`01-offer-profile.md`, mailing address). If it is missing, stop and ask the user.
- **Clear opt-out line**, working for at least 30 days after sending, honored within 10 business days (this workspace honors it immediately and permanently).
- Do not send to an address after an opt-out. Do not sell or transfer opted-out addresses.
- Label as an advertisement where the message is plainly one, when the user's counsel advises. A short honest message from a named person is usually clear on its own.

## Canada: CASL (flag)

CASL is stricter than the US. Commercial electronic messages to Canadian recipients generally need **consent** (express, or implied in narrow cases such as an existing business relationship or a published business address with no "do not contact" statement and a message relevant to the recipient's role).
- **Flag every Canadian recipient.** Show the flag in the evaluation (Geography line) and ask the user before drafting any email or LinkedIn message.
- Do not rely on the "published business address" exception without the user confirming the facts.
- Include sender identity, contact details and a working unsubscribe line.

## Other regions

For any country not covered here (for example Australia, Switzerland, the Gulf states, Brazil, or others), say plainly that the rules were not checked, name the main concern (consent, local-language opt-out, data protection registration) and ask the user to confirm the local rule before any first contact. Do not assume the US rules apply.

## Opt-out handling and `do_not_contact`

1. **Opt-out wording in every cold email** (`05-email-templates.md` for options). It must be honest, visible, and easy to use (reply "no" or "stop" is enough).
2. **Any request to stop, unsubscribe, delete, or not be contacted is final.** Treat these and similar signals as opt-out: "stop", "remove me", "unsubscribe", "do not contact", "not interested, please don't write again", a complaint.
3. On an opt-out, immediately:
   - Set the pipeline status to `do_not_contact` (final, permanent) via `/outcome`.
   - Mark the lead `disqualified` in `prospects/seen_leads.json` with the note "opt-out" (no commas).
   - Stop all drafts and follow-ups for that company. Do not draft a "goodbye" re-pitch.
4. `do_not_contact` applies to the **company key** and all contacts there, unless the person said only they personally do not want contact. In that case, record that precisely in notes and ask the user before contacting anyone else at the company.
5. A `do_not_contact` row **excludes that key from `/find`, `/rank` and `/pitch` forever.** There is no override. `04-lead-evaluation.md` Do-not-contact gate enforces it. A user who wants to contact such a company anyway is told this plainly.
6. Never delete the `do_not_contact` row. It is the suppression list.

## Draft-time checklist (run for each outreach pack)

| # | Check | Pass |
|---|---|---|
| 1 | Recipient country identified; Canada, sole traders and unknown regions flagged and confirmed with the user | |
| 2 | Contact route was published by the person or company (source URL recorded), not guessed or scraped | |
| 3 | Only business role data used in the message and the files | |
| 4 | EU or UK recipient: lawful basis note written in `research.md` | |
| 5 | Opt-out line present, honest, visible | |
| 6 | Sender identity present (name, company); mailing address present for US recipients | |
| 7 | Subject and header not deceptive (no fake Re:, no false urgency) | |
| 8 | `do_not_contact` check passed (no do_not_contact row for this key) | |
| 9 | robots.txt and site terms respected for every page fetched | |
| 10 | Nothing was sent automatically | |

Any failed row stops the draft. State which one and what the user must supply or decide.
