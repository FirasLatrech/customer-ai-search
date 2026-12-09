---
framework_version: 0.1.0
---

# Ideal Customer Profile (ICP)

<!-- SETUP: /setup fills every [PLACEHOLDER] below. 04-lead-evaluation.md scores leads against this file. -->

## Firmographics

| Dimension | Target | Acceptable | Out of scope |
|---|---|---|---|
| Industries | [TARGET_INDUSTRIES] | [ADJACENT_INDUSTRIES] | [EXCLUDED_INDUSTRIES] |
| Company size (employees) | [TARGET_SIZE_RANGE] | [ACCEPTABLE_SIZE_RANGE] | [TOO_SMALL_OR_TOO_BIG] |
| Revenue or funding stage | [TARGET_REVENUE_OR_STAGE] | [ACCEPTABLE] | [OUT_OF_SCOPE] |
| Business model | [B2B_B2C_MARKETPLACE_ETC] | [ACCEPTABLE] | [OUT_OF_SCOPE] |
| Tech or process maturity | [MATURITY_DESCRIPTION] | [ACCEPTABLE] | [OUT_OF_SCOPE] |

## Geographies

- **Target:** [TARGET_COUNTRIES_AND_REGIONS]
- **Acceptable (lower priority):** [ACCEPTABLE_COUNTRIES]
- **Excluded (Geography gate fails):** [EXCLUDED_COUNTRIES]
- **Regulated regions needing extra care (see `11-compliance.md`):** [EU_UK_CANADA_FLAGS]

## Languages

| Language | Can write outreach | Can run calls | Notes |
|---|---|---|---|
| [LANGUAGE_1] | [YES_OR_NO] | [YES_OR_NO] | [NOTES] |
| [LANGUAGE_2] | [YES_OR_NO] | [YES_OR_NO] | [NOTES] |

A prospect whose working language is not in this table fails the Language gate in `04-lead-evaluation.md`.

## Personas

Repeat the block for each buyer role. Titles vary by company, so list variants.

### Persona 1: [PERSONA_NAME] (decision maker | champion | influencer | blocker)

- **Title variants:** [TITLE_1], [TITLE_2], [TITLE_3]
- **Reports to / works with:** [REPORTING_LINE]
- **Pains, in their words:** [PAIN_1]; [PAIN_2]; [PAIN_3]
- **What they are measured on:** [KPIS]
- **What they fear:** [RISKS]
- **Where they read or talk:** [CHANNELS]
- **Best first channel:** [EMAIL_LINKEDIN_PHONE_REFERRAL]

### Persona 2: [PERSONA_NAME]

- **Title variants:** [TITLES]
- **Pains, in their words:** [PAINS]
- **What they are measured on:** [KPIS]
- **Best first channel:** [CHANNEL]

## Buying triggers

Events that make the pain urgent. A trigger seen in the last 90 days raises the `timing` score. Each must be observable from public sources.

| Trigger | Where it shows up | Why it matters for the offer |
|---|---|---|
| Hiring for [ROLE] | Careers page, open-role listings | [PAIN_IT_INDICATES] |
| Funding round | News, press page | [WHY] |
| Expansion (new market, office, product line) | News, blog, LinkedIn | [WHY] |
| Leadership change in [FUNCTION] | LinkedIn, press | [WHY] |
| Tech change or migration | Open-role ads, case studies, site source | [WHY] |
| Regulation or deadline | Official sources | [WHY] |
| [CUSTOM_TRIGGER] | [WHERE] | [WHY] |

## Evidence of need (used by the `need` score)

Public signs that the pain exists even without a trigger:
- [NEED_SIGNAL_1] (example: site loads slowly, no online booking, outdated stack)
- [NEED_SIGNAL_2]
- [NEED_SIGNAL_3]

## Disqualifiers (Deal-breaker gate)

Any of these fails the lead outright:
- [DISQUALIFIER_1] (example: already a customer, in-house team of 20+ for this function)
- [DISQUALIFIER_2] (example: sector we do not serve)
- [DISQUALIFIER_3] (example: direct competitor)

## Existing customers and competitors (Existing customer/competitor gate)

- **Current customers (do not cold-pitch):** [CUSTOMER_DOMAINS]
- **Competitors:** [COMPETITOR_DOMAINS]
- **Partners or referrers (use referral channel instead):** [PARTNER_DOMAINS]

## Target deal size

- **Sweet spot:** [DEAL_SIZE_SWEET_SPOT]
- **Floor:** [DEAL_SIZE_FLOOR]

## Notes on the ideal buying process

- **Typical cycle length:** [SALES_CYCLE]
- **Who signs:** [SIGNER_ROLE]
- **Who must be consulted:** [CONSULTED_ROLES]
