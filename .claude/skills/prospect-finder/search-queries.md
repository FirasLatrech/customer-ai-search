# Search Queries for the Prospect Finder

<!-- SETUP: /setup fills every [PLACEHOLDER] from 01-offer-profile.md and 02-ideal-customer-profile.md. -->

## Installed lead sources (primary for `/find`)

`/find` runs every enabled source skill under `.agents/skills/*/SKILL.md` first (a directory, marketplace or API built with `/add-source`). None ship by default. The `site:` queries below are the **WebSearch fallback**: used when no source is installed, for categories no source covers, or when a source fails.

**Language scope:** write each category in every language of the Languages table in `02-ideal-customer-profile.md`. Translate keywords naturally rather than word for word.

**Plain terms** blocks are what source CLIs consume: one term per line, one CLI call per term, no `OR`, no `site:`, no location (the CLI's location flag carries it). **WebSearch-only** blocks use Google syntax (`site:`, quotes, `OR`) and are never passed to a CLI.

**Organize by buyer need, not product name.** Name queries after the problem the offer solves and the kinds of companies that have it.

## Placeholders used below

`[TARGET_INDUSTRY]` industry from the ICP, `[CITY]`, `[COUNTRY]` geography, `[PAIN_ROLE]` a role whose open position signals the pain, `[TECH]` a tool or platform that signals a fit, `[ASSOCIATION_SITE]`, `[DIRECTORY_SITE]`, `[EVENT_NAME]`, `[COMPETITOR]` a competitor or alternative, `[SIZE_TERM]` a size word such as "SME" or "mid-sized".

The Arabic blocks below use Modern Standard Arabic. Use them when Arabic is in the ICP Languages table. Keep placeholder names in Latin letters so `/setup` can fill them. Use natural Arabic industry, role and location terms where appropriate; keep brand and product names unchanged.

## Priority 1: Direct ICP discovery

Companies that match industry, size and geography. Highest volume, weakest signal, so pair with a trigger query when possible.

#### Plain terms (Arabic, source CLIs)

```
شركات [TARGET_INDUSTRY]
[TARGET_INDUSTRY] [SIZE_TERM]
مصانع [TARGET_INDUSTRY]
```

#### WebSearch-only (Arabic, `site:` fallback)

```
"شركات [TARGET_INDUSTRY]" [CITY] [COUNTRY]
"[TARGET_INDUSTRY]" "[SIZE_TERM]" [COUNTRY] -دليل
"[TARGET_INDUSTRY]" "من نحن" "موظف" [CITY]
site:[COUNTRY_TLD] "[TARGET_INDUSTRY]" "اتصل بنا" [CITY]
site:linkedin.com/company "[TARGET_INDUSTRY]" [COUNTRY]
```

#### Plain terms (source CLIs)

```
[TARGET_INDUSTRY] companies
[TARGET_INDUSTRY] [SIZE_TERM]
[TARGET_INDUSTRY] manufacturers
```

#### WebSearch-only (`site:` fallback)

```
"[TARGET_INDUSTRY] companies" [CITY] [COUNTRY]
"[TARGET_INDUSTRY]" "[SIZE_TERM]" [COUNTRY] -directory
"[TARGET_INDUSTRY]" "about us" "employees" [CITY]
site:[COUNTRY_TLD] "[TARGET_INDUSTRY]" "contact us" [CITY]
site:linkedin.com/company "[TARGET_INDUSTRY]" [COUNTRY]
```

## Priority 2: Hiring signals

An open role for `[PAIN_ROLE]` means the company feels the pain the offer solves and is investing in it now. Search open roles at target companies, but the lead is the company, not the listing.

#### Plain terms (Arabic, source CLIs)

```
مطلوب [PAIN_ROLE]
[PAIN_ROLE] [TARGET_INDUSTRY]
مدير [PAIN_ROLE]
```

#### WebSearch-only (Arabic, `site:` fallback)

```
"مطلوب" "[PAIN_ROLE]" [TARGET_INDUSTRY] [CITY]
"انضم إلى فريقنا" "[PAIN_ROLE]" [COUNTRY]
inurl:careers "[PAIN_ROLE]" [TARGET_INDUSTRY]
site:linkedin.com/jobs "[PAIN_ROLE]" [COUNTRY]
site:indeed.com "[PAIN_ROLE]" [CITY]
inurl:jobs "[PAIN_ROLE]" [TARGET_INDUSTRY]
```

#### Plain terms (source CLIs)

```
hiring [PAIN_ROLE]
[PAIN_ROLE] [TARGET_INDUSTRY]
[PAIN_ROLE] manager
```

#### WebSearch-only (`site:` fallback)

```
"hiring" "[PAIN_ROLE]" [TARGET_INDUSTRY] [CITY]
"we are hiring" "[PAIN_ROLE]" [COUNTRY]
inurl:careers "[PAIN_ROLE]" [TARGET_INDUSTRY]
site:linkedin.com/jobs "[PAIN_ROLE]" [COUNTRY]
site:indeed.com "[PAIN_ROLE]" [CITY]
inurl:jobs "[PAIN_ROLE]" [TARGET_INDUSTRY]
```

Job boards are only a pointer here: take the employer name from the listing, then find the company's own website by search. Never store the listing URL as the lead's `website`.

Rule: the signal is stored from the company's own careers page after a light fetch, with its date. A search snippet alone is a lead, not a signal.

## Priority 3: Funding and expansion news

Fresh money or growth makes budget and urgency likely. Use sources from the last 90 days.

#### Plain terms (Arabic, source CLIs)

```
[TARGET_INDUSTRY] جولة تمويل
[TARGET_INDUSTRY] افتتاح مكتب جديد
[TARGET_INDUSTRY] توسع
```

#### WebSearch-only (Arabic, `site:` fallback)

```
"[TARGET_INDUSTRY]" "جولة تمويل" OR "تمويل جديد" OR "جولة تمويل أولى" [COUNTRY] 2026
"[TARGET_INDUSTRY]" "افتتاح فرع جديد" OR "التوسع في" OR "إطلاق العمليات في" [COUNTRY]
site:[LOCAL_BUSINESS_NEWS_SITE] "[TARGET_INDUSTRY]" "توسع" OR "استثمار"
"[TARGET_INDUSTRY]" "تعلن" "منتج جديد" OR "منشأة جديدة" [CITY]
```

#### Plain terms (source CLIs)

```
[TARGET_INDUSTRY] raises funding
[TARGET_INDUSTRY] opens new office
[TARGET_INDUSTRY] expansion
```

#### WebSearch-only (`site:` fallback)

```
"[TARGET_INDUSTRY]" "raises" OR "secures funding" OR "Series A" [COUNTRY] 2026
"[TARGET_INDUSTRY]" "opens new" OR "expands to" OR "launches in" [COUNTRY]
site:[LOCAL_BUSINESS_NEWS_SITE] "[TARGET_INDUSTRY]" "expansion" OR "investment"
"[TARGET_INDUSTRY]" "announces" "new product" OR "new facility" [CITY]
```

## Priority 4: Tech-stack signals

Companies using (or struggling with) `[TECH]` that the offer integrates with, replaces or depends on.

#### Plain terms (Arabic, source CLIs)

```
[TECH] [TARGET_INDUSTRY]
الانتقال إلى [TECH]
شريك [TECH]
```

#### WebSearch-only (Arabic, `site:` fallback)

```
"مدعوم بتقنية [TECH]" [TARGET_INDUSTRY] [COUNTRY]
"بني باستخدام [TECH]" [TARGET_INDUSTRY]
site:[TECH_VENDOR_SITE] "عميل" OR "دراسة حالة" [TARGET_INDUSTRY] [COUNTRY]
"[TECH]" "نستخدم" [TARGET_INDUSTRY] وظائف
```

#### Plain terms (source CLIs)

```
[TECH] [TARGET_INDUSTRY]
[TECH] migration
[TECH] partner
```

#### WebSearch-only (`site:` fallback)

```
"powered by [TECH]" [TARGET_INDUSTRY] [COUNTRY]
"built with [TECH]" [TARGET_INDUSTRY]
site:[TECH_VENDOR_SITE] "customer" OR "case study" [TARGET_INDUSTRY] [COUNTRY]
"[TECH]" "we use" [TARGET_INDUSTRY] careers
```

## Priority 5: Directories, marketplaces, associations

Curated lists of companies in the segment. Read only public listing pages a visitor can open, respect robots.txt and each site's terms, and never scrape in bulk. A directory page is a source for names. The company's own site is found separately.

#### Plain terms (Arabic, source CLIs)

```
[TARGET_INDUSTRY] أعضاء الجمعية
دليل شركات [TARGET_INDUSTRY]
قائمة موردي [TARGET_INDUSTRY]
```

#### WebSearch-only (Arabic, `site:` fallback)

```
site:[ASSOCIATION_SITE] "الأعضاء" [CITY]
site:[DIRECTORY_SITE] "[TARGET_INDUSTRY]" [COUNTRY]
"جمعية [TARGET_INDUSTRY]" "قائمة الأعضاء" [COUNTRY]
"أفضل شركات [TARGET_INDUSTRY] في [CITY]" 2026
site:clutch.co OR site:g2.com "[TARGET_INDUSTRY]" [COUNTRY]
```

#### Plain terms (source CLIs)

```
[TARGET_INDUSTRY] association members
[TARGET_INDUSTRY] directory
[TARGET_INDUSTRY] suppliers list
```

#### WebSearch-only (`site:` fallback)

```
site:[ASSOCIATION_SITE] "members" [CITY]
site:[DIRECTORY_SITE] "[TARGET_INDUSTRY]" [COUNTRY]
"[TARGET_INDUSTRY] association" "member list" [COUNTRY]
"top [TARGET_INDUSTRY] companies in [CITY]" 2026
site:clutch.co OR site:g2.com "[TARGET_INDUSTRY]" [COUNTRY]
```

## Priority 6: Events and exhibitor lists

Exhibitors and sponsors have budget, are in market, and publish their names on purpose.

#### Plain terms (Arabic, source CLIs)

```
[EVENT_NAME] العارضون
رعاة مؤتمر [TARGET_INDUSTRY]
معرض [TARGET_INDUSTRY]
```

#### WebSearch-only (Arabic, `site:` fallback)

```
"[EVENT_NAME]" "العارضون" 2026
"[EVENT_NAME]" "الرعاة" OR "الشركاء"
"مؤتمر [TARGET_INDUSTRY]" 2026 "المتحدثون" [COUNTRY]
"معرض [TARGET_INDUSTRY]" "قائمة العارضين" [CITY]
```

#### Plain terms (source CLIs)

```
[EVENT_NAME] exhibitors
[TARGET_INDUSTRY] conference sponsors
[TARGET_INDUSTRY] trade fair
```

#### WebSearch-only (`site:` fallback)

```
"[EVENT_NAME]" "exhibitors" 2026
"[EVENT_NAME]" "sponsors" OR "partners"
"[TARGET_INDUSTRY] conference" 2026 "speakers" [COUNTRY]
"[TARGET_INDUSTRY] trade fair" "exhibitor list" [CITY]
```

## Priority 7: Competitor customer lists (public case studies)

Companies a competitor or alternative has publicly shown as customers prove the need exists and the budget has been spent. Use only what the competitor publishes (case studies, "trusted by" logos with names). A company that already bought from a competitor is also a replacement or complement lead: check the Existing customer/competitor gate and the objection `We already use X` in `08-objection-handling.md` before pitching.

#### Plain terms (Arabic, source CLIs)

```
عملاء [COMPETITOR]
[COMPETITOR] دراسة حالة
بديل [COMPETITOR]
```

#### WebSearch-only (Arabic, `site:` fallback)

```
site:[COMPETITOR_SITE] "دراسة حالة" OR "قصة عميل" [TARGET_INDUSTRY]
site:[COMPETITOR_SITE] "يثق بنا" OR "عملاؤنا"
"بديل [COMPETITOR]" [TARGET_INDUSTRY]
"انتقلنا من [COMPETITOR]" [TARGET_INDUSTRY]
"مقارنة [COMPETITOR]" [TARGET_INDUSTRY] [COUNTRY]
```

#### Plain terms (source CLIs)

```
[COMPETITOR] customers
[COMPETITOR] case study
[COMPETITOR] alternative
```

#### WebSearch-only (`site:` fallback)

```
site:[COMPETITOR_SITE] "case study" OR "customer story" [TARGET_INDUSTRY]
site:[COMPETITOR_SITE] "trusted by" OR "our customers"
"[COMPETITOR] alternative" [TARGET_INDUSTRY]
"switched from [COMPETITOR]" [TARGET_INDUSTRY]
"[COMPETITOR] vs" [TARGET_INDUSTRY] [COUNTRY]
```

## Query hygiene

- One concept per query. Add one location term, not five.
- Prefer queries that land on company-owned pages (about, careers, news).
- Drop results that are aggregators or directories as the "website". Search for the company by name to find its own site.
- Exclude sites and companies already in `02-ideal-customer-profile.md` (customers, competitors, partners).
- Prefer the last 90 days for signal queries. Add the year or a recent month to news queries.
- Do not search for or collect personal email addresses. Contacts come later, from the company's own pages, in `/pitch`.
