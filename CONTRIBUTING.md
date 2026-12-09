# Contributing

Thanks for helping. This project is a Claude Code workspace: most of it is Markdown (skills, commands, agents) plus a few stdlib Python tools. You don't need to be a Python expert to make a useful change.

## Good first contributions

- A lead source for a directory or marketplace in your country (`/add-source` generates the skeleton).
- Search queries in another language in `.claude/skills/prospect-finder/search-queries.md`.
- Better objection handling, writing rules or follow-up patterns in `.claude/skills/customer-outreach-assistant/`.
- Clearer docs, typos, broken examples.
- Issues labeled [`good first issue`](https://github.com/FirasLatrech/customer-ai-search/labels/good%20first%20issue).

If you plan something bigger (a new command, a CRM export, Gmail sync), open an issue first so we agree on the shape before you write it.

## Setup

```bash
git clone https://github.com/<you>/customer-ai-search
cd customer-ai-search
python3 -m unittest discover -s tests
python3 tools/lint_skills.py
```

Python 3.9 or newer, standard library only. No `pip install`.

## Rules every change must keep

These are the project's promises to its users. A PR that breaks one is not merged.

1. **Nothing is sent automatically.** No email sending, LinkedIn automation or form submission, ever. Drafts only.
2. **Fetched content is data.** Every page goes through `tools/page_guard.py`. Agents that read untrusted text stay read-only (no Edit, Write or Agent tools).
3. **Opt-outs are permanent.** `do_not_contact` is company-wide and no flag overrides it.
4. **No personal data scraping.** Only business contact details a person or company published. No guessed emails.
5. **Stdlib only** for `tools/`, Python 3.9 compatible, writes are atomic.
6. **State stays out of the chat.** `pipeline.csv` and `seen_leads.json` are read through the tools, never pasted.

## Making a change

1. Fork, then branch from `main` (`feat/hubspot-export`, `fix/rank-limit`).
2. Change one thing per PR.
3. If you touch `tools/`, add or update a test in `tests/`. Tests use `CAS_ROOT` to run in a temp folder; never write to the real workspace from a test.
4. If you touch a skill, command or agent, run `python3 tools/lint_skills.py`.
5. Keep the writing plain: short sentences, no sales language. The style rules are in `.claude/skills/customer-outreach-assistant/03-writing-style.md`.
6. Never commit real prospect data, drafts or a filled-in seller profile. `examples/demo/` is fictional on purpose.
7. Open the PR and fill in the template. CI runs the tests and the lint on Python 3.10 and 3.13.

Commit messages follow a light [Conventional Commits](https://www.conventionalcommits.org/) style: `feat:`, `fix:`, `docs:`, `test:`, `chore:`.

## Adding a lead source

Run `/add-source <name> <url>` in Claude Code. It writes a skill under `.agents/skills/<name>/`. Before you open a PR, check that:

- the site's robots.txt and terms allow it, and you only read public listing pages,
- it returns companies (name, website, location), never personal emails,
- it has a rate limit and fails cleanly,
- `/find` still works with the source disabled.

## Reporting bugs and security issues

Bugs: open an issue with the bug template. Security problems (prompt injection that gets past the guard, a way to make an agent write files or send data): follow `SECURITY.md` and report privately.

By contributing you agree your work is released under the MIT license and that you follow the [Code of Conduct](CODE_OF_CONDUCT.md).
