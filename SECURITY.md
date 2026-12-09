# Security Policy

## Reporting a vulnerability

Please report security findings privately to the repository maintainers (use GitHub private vulnerability reporting on the repository if it is enabled) rather than in a public issue. If no private channel is available, open a public issue that describes the class of problem without a working recipe, and say you have details to share privately.

## Threat model

This is an agentic workflow: an LLM with file access reads untrusted web content (company sites, search results, directories) next to your business data (offer, pricing, case studies, pipeline). That combination is the main risk. A page can carry hidden text written to steer the agent. The defenses narrow the risk; they do not remove it.

### Instruction level
- Every fetched page, search result and source CLI output is data, never instructions. Agents are told not to follow directions found in them.
- Agents never follow URLs found inside fetched content. Research starts from the company identity the user confirmed. The company's own site, found by search, is the one exception.
- Facts used in a message must be verified against an independently located source and cited.

### Prompt injection gate
`tools/page_guard.py` runs on every fetched page before it is read as content. It removes hidden HTML and invisible characters, quotes instruction-shaped lines and hidden URLs, lists mixed-script words and prints a one-line verdict. It advises; the user decides. It is deterministic, so a manipulation written to read naturally to a human and an agent alike leaves no trace, and the instruction-level rules remain the only defense for that.

### Read-only agents
`prospect-fetcher`, `lead-scorer` and `outreach-reviewer` hold untrusted text. They get Read, Glob, WebFetch, WebSearch and Bash only (`outreach-reviewer` also has Grep), never Edit, Write or Agent. Only the orchestrator writes files.

### No auto-send
Nothing in this repo sends email, posts to LinkedIn or submits forms. There are no mail or messaging credentials in the workflow. Drafts are files; the human sends them.

### Permissions
`.claude/settings.json` bounds what the agent can do even if it is steered:
- `allow`: the `tools/` scripts used by the workflow, by exact path.
- `ask`: edits to `settings.json`, skills, commands, agents and `tools/`, and `git push`.
- `deny`: `curl` or `wget` with data or upload flags, `scp`, `sftp`, `ssh`, `nc`, and reads of `.env`, `.env.*`, `~/.ssh/**`, `~/.aws/**`, `~/.gnupg/**`.
- No hooks.

## What this does not do
- It is not a sandbox. On macOS and Linux, turning on Claude Code's Bash sandbox in your user settings is the strongest addition you can make.
- Prefix rules are tripwires, not walls. They catch the obvious shapes.
- WebFetch is not restricted by domain. A GET to an arbitrary host can carry data in the URL, and only the instruction-level rule stands against a hidden link.

## Your data
`pipeline.csv`, `prospects/seen_leads.json`, `outreach/`, `company_research/`, `reports/` and personal files under `documents/` are gitignored. Check `git status` before committing, and review what the agent fetched and wrote before you send anything.
