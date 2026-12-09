# documents/

Drop your own material here. `/setup` Path A reads this folder to build your seller profile and ICP. Everything in these folders except this README and the `.gitkeep` files is gitignored, so your files stay local.

| Folder | What to put in it |
|---|---|
| `case_studies/` | Case studies, success stories, project write-ups. Include the client, the problem, what you did and the measurable result. |
| `testimonials/` | Client quotes, reviews, reference letters. Include the name, role and company, and whether you may use it publicly. |
| `pitch/` | Pitch decks, one-pagers, pricing sheets, service descriptions, proposals you have sent. |
| `website/` | Saved copies of your own site pages (about, services, pricing) as text, Markdown or PDF. |
| `past_outreach/` | Cold emails and LinkedIn messages you wrote before, especially the ones that got replies. They teach `/setup` your voice. |

Plain text, Markdown, PDF and DOCX all work. If you have no documents, use `/setup` Path B (your website URL) or Path C (an interview) instead.

Outreach claims may only use what is in these folders, in `CLAUDE.md` or in `01-offer-profile.md`. If a number or client name is not written down somewhere here, it will not appear in a draft.

## Outreach folder naming

`/pitch` writes drafts to `outreach/<company>/`. The folder name comes from the lead key (`python3 tools/lead_key.py --company "Acme Inc" --website https://www.acme.com`):

- The key is the company's registrable domain, lowercased, without `www.` (for example `acme.com`).
- If no website is known, the key is `name:` plus a slug of the company name.
- The folder name is the key with any `name:` prefix removed and every character outside `[a-z0-9.-]` replaced by `-`.

So `acme.com` gives `outreach/acme.com/`, and a lead named "Cafe Du Port" with no known website (key `name:cafe-du-port`) gives `outreach/cafe-du-port/`.
