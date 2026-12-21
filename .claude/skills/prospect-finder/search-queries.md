# Search Queries for the Prospect Finder

<!-- SETUP: /setup fills every [PLACEHOLDER] from 01-offer-profile.md and 02-ideal-customer-profile.md. -->

## Installed lead sources (primary for `/find`)

`/find` runs every enabled source skill under `.agents/skills/*/SKILL.md` first (a directory, marketplace or API built with `/add-source`). None ship by default. The `site:` queries below are the **WebSearch fallback**: used when no source is installed, for categories no source covers, or when a source fails.

**Language scope:** write each category in every language of the Languages table in `02-ideal-customer-profile.md`. Translate keywords naturally rather than word for word.

Each category includes French and Arabic (Modern Standard Arabic) variants for profiles that list those languages. Select the blocks for the profile's languages. Keep placeholder names in Latin letters when running `/setup`; use the target market's vocabulary for the values it fills in. Brand names, domains and search operators stay unchanged.

**Plain terms** blocks are what source CLIs consume: one term per line, one CLI call per term, no `OR`, no `site:`, no location (the CLI's location flag carries it). **WebSearch-only** blocks use Google syntax (`site:`, quotes, `OR`) and are never passed to a CLI.

**Organize by buyer need, not product name.** Name queries after the problem the offer solves and the kinds of companies that have it.

## Placeholders used below

`[TARGET_INDUSTRY]` industry from the ICP, `[CITY]`, `[COUNTRY]` geography, `[PAIN_ROLE]` a role whose open position signals the pain, `[TECH]` a tool or platform that signals a fit, `[ASSOCIATION_SITE]`, `[DIRECTORY_SITE]`, `[EVENT_NAME]`, `[COMPETITOR]` a competitor or alternative, `[SIZE_TERM]` a size word such as "SME" or "mid-sized".

## Priority 1: Direct ICP discovery

Companies that match industry, size and geography. Highest volume, weakest signal, so pair with a trigger query when possible.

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

#### Plain terms (source CLIs, French)

```
entreprises [TARGET_INDUSTRY]
[TARGET_INDUSTRY] [SIZE_TERM]
fabricants [TARGET_INDUSTRY]
```

#### WebSearch-only (`site:` fallback, French)

```
"[TARGET_INDUSTRY]" entreprises [CITY] [COUNTRY]
"[TARGET_INDUSTRY]" "[SIZE_TERM]" [COUNTRY] -annuaire
"[TARGET_INDUSTRY]" "qui sommes-nous" "salariés" [CITY]
site:[COUNTRY_TLD] "[TARGET_INDUSTRY]" "contact" [CITY]
site:linkedin.com/company "[TARGET_INDUSTRY]" [COUNTRY]
```

#### Plain terms (source CLIs, Arabic)

```
شركات [TARGET_INDUSTRY]
[TARGET_INDUSTRY] [SIZE_TERM]
مصانع [TARGET_INDUSTRY]
```

#### WebSearch-only (`site:` fallback, Arabic)

```
"شركات [TARGET_INDUSTRY]" [CITY] [COUNTRY]
"[TARGET_INDUSTRY]" "[SIZE_TERM]" [COUNTRY] -دليل
"[TARGET_INDUSTRY]" "من نحن" "موظف" [CITY]
site:[COUNTRY_TLD] "[TARGET_INDUSTRY]" "اتصل بنا" [CITY]
site:linkedin.com/company "[TARGET_INDUSTRY]" [COUNTRY]
```

## Priority 2: Hiring signals

An open role for `[PAIN_ROLE]` means the company feels the pain the offer solves and is investing in it now. Search open roles at target companies, but the lead is the company, not the listing.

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

#### Plain terms (source CLIs, French)

```
recrutement [PAIN_ROLE]
[PAIN_ROLE] [TARGET_INDUSTRY]
offre d'emploi [PAIN_ROLE]
```

#### WebSearch-only (`site:` fallback, French)

```
"recrute" "[PAIN_ROLE]" [TARGET_INDUSTRY] [CITY]
"nous recrutons" "[PAIN_ROLE]" [COUNTRY]
inurl:recrutement "[PAIN_ROLE]" [TARGET_INDUSTRY]
site:linkedin.com/jobs "[PAIN_ROLE]" [COUNTRY]
site:indeed.com "[PAIN_ROLE]" [CITY]
inurl:carrieres "[PAIN_ROLE]" [TARGET_INDUSTRY]
```

#### Plain terms (source CLIs, Arabic)

```
مطلوب [PAIN_ROLE]
[PAIN_ROLE] [TARGET_INDUSTRY]
مدير [PAIN_ROLE]
```

#### WebSearch-only (`site:` fallback, Arabic)

```
"مطلوب" "[PAIN_ROLE]" [TARGET_INDUSTRY] [CITY]
"انضم إلى فريقنا" "[PAIN_ROLE]" [COUNTRY]
inurl:careers "[PAIN_ROLE]" [TARGET_INDUSTRY]
site:linkedin.com/jobs "[PAIN_ROLE]" [COUNTRY]
site:indeed.com "[PAIN_ROLE]" [CITY]
inurl:jobs "[PAIN_ROLE]" [TARGET_INDUSTRY]
```

## Priority 3: Funding and expansion news

Fresh money or growth makes budget and urgency likely. Use sources from the last 90 days.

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

#### Plain terms (source CLIs, French)

```
levée de fonds [TARGET_INDUSTRY]
[TARGET_INDUSTRY] nouveau bureau
[TARGET_INDUSTRY] développement international
```

#### WebSearch-only (`site:` fallback, French)

```
"[TARGET_INDUSTRY]" ("levée de fonds" OR "financement" OR "série A") [COUNTRY] 2026
"[TARGET_INDUSTRY]" ("ouvre" OR "s'implante" OR "se développe") [COUNTRY]
site:[LOCAL_BUSINESS_NEWS_SITE] "[TARGET_INDUSTRY]" ("expansion" OR "investissement")
"[TARGET_INDUSTRY]" "annonce" ("nouveau produit" OR "nouveau site") [CITY]
```

#### Plain terms (source CLIs, Arabic)

```
[TARGET_INDUSTRY] جولة تمويل
[TARGET_INDUSTRY] افتتاح مكتب جديد
[TARGET_INDUSTRY] توسع
```

#### WebSearch-only (`site:` fallback, Arabic)

```
"[TARGET_INDUSTRY]" "جولة تمويل" OR "تمويل جديد" OR "جولة تمويل أولى" [COUNTRY] 2026
"[TARGET_INDUSTRY]" "افتتاح فرع جديد" OR "التوسع في" OR "إطلاق العمليات في" [COUNTRY]
site:[LOCAL_BUSINESS_NEWS_SITE] "[TARGET_INDUSTRY]" "توسع" OR "استثمار"
"[TARGET_INDUSTRY]" "تعلن" "منتج جديد" OR "منشأة جديدة" [CITY]
```

## Priority 4: Tech-stack signals

Companies using (or struggling with) `[TECH]` that the offer integrates with, replaces or depends on.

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

#### Plain terms (source CLIs, French)

```
[TECH] [TARGET_INDUSTRY]
migration [TECH]
partenaire [TECH]
```

#### WebSearch-only (`site:` fallback, French)

```
"propulsé par [TECH]" [TARGET_INDUSTRY] [COUNTRY]
"développé avec [TECH]" [TARGET_INDUSTRY]
site:[TECH_VENDOR_SITE] ("client" OR "étude de cas") [TARGET_INDUSTRY] [COUNTRY]
"[TECH]" "nous utilisons" [TARGET_INDUSTRY] recrutement
```

#### Plain terms (source CLIs, Arabic)

```
[TECH] [TARGET_INDUSTRY]
الانتقال إلى [TECH]
شريك [TECH]
```

#### WebSearch-only (`site:` fallback, Arabic)

```
"مدعوم بتقنية [TECH]" [TARGET_INDUSTRY] [COUNTRY]
"بني باستخدام [TECH]" [TARGET_INDUSTRY]
site:[TECH_VENDOR_SITE] "عميل" OR "دراسة حالة" [TARGET_INDUSTRY] [COUNTRY]
"[TECH]" "نستخدم" [TARGET_INDUSTRY] وظائف
```

## Priority 5: Directories, marketplaces, associations

Curated lists of companies in the segment. Read only public listing pages a visitor can open, respect robots.txt and each site's terms, and never scrape in bulk. A directory page is a source for names. The company's own site is found separately.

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

#### Plain terms (source CLIs, French)

```
[TARGET_INDUSTRY] membres association
annuaire [TARGET_INDUSTRY]
liste fournisseurs [TARGET_INDUSTRY]
```

#### WebSearch-only (`site:` fallback, French)

```
site:[ASSOCIATION_SITE] ("membres" OR "adhérents") [CITY]
site:[DIRECTORY_SITE] "[TARGET_INDUSTRY]" [COUNTRY]
"association [TARGET_INDUSTRY]" ("membres" OR "adhérents") [COUNTRY]
classement entreprises "[TARGET_INDUSTRY]" [CITY] 2026
(site:clutch.co OR site:g2.com) "[TARGET_INDUSTRY]" [COUNTRY]
```

#### Plain terms (source CLIs, Arabic)

```
[TARGET_INDUSTRY] أعضاء الجمعية
دليل شركات [TARGET_INDUSTRY]
قائمة موردي [TARGET_INDUSTRY]
```

#### WebSearch-only (`site:` fallback, Arabic)

```
site:[ASSOCIATION_SITE] "الأعضاء" [CITY]
site:[DIRECTORY_SITE] "[TARGET_INDUSTRY]" [COUNTRY]
"جمعية [TARGET_INDUSTRY]" "قائمة الأعضاء" [COUNTRY]
"أفضل شركات [TARGET_INDUSTRY] في [CITY]" 2026
site:clutch.co OR site:g2.com "[TARGET_INDUSTRY]" [COUNTRY]
```

## Priority 6: Events and exhibitor lists

Exhibitors and sponsors have budget, are in market, and publish their names on purpose.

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

#### Plain terms (source CLIs, French)

```
[EVENT_NAME] exposants
[TARGET_INDUSTRY] sponsors conférence
[TARGET_INDUSTRY] salon professionnel
```

#### WebSearch-only (`site:` fallback, French)

```
"[EVENT_NAME]" "exposants" 2026
"[EVENT_NAME]" ("sponsors" OR "partenaires")
"conférence [TARGET_INDUSTRY]" 2026 "intervenants" [COUNTRY]
"salon [TARGET_INDUSTRY]" "liste des exposants" [CITY]
```

#### Plain terms (source CLIs, Arabic)

```
[EVENT_NAME] العارضون
رعاة مؤتمر [TARGET_INDUSTRY]
معرض [TARGET_INDUSTRY]
```

#### WebSearch-only (`site:` fallback, Arabic)

```
"[EVENT_NAME]" "العارضون" 2026
"[EVENT_NAME]" "الرعاة" OR "الشركاء"
"مؤتمر [TARGET_INDUSTRY]" 2026 "المتحدثون" [COUNTRY]
"معرض [TARGET_INDUSTRY]" "قائمة العارضين" [CITY]
```

## Priority 7: Competitor customer lists (public case studies)

Companies a competitor or alternative has publicly shown as customers prove the need exists and the budget has been spent. Use only what the competitor publishes (case studies, "trusted by" logos with names). A company that already bought from a competitor is also a replacement or complement lead: check the Existing customer/competitor gate and the objection `We already use X` in `08-objection-handling.md` before pitching.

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

#### Plain terms (source CLIs, French)

```
[COMPETITOR] clients
[COMPETITOR] étude de cas
alternative [COMPETITOR]
```

#### WebSearch-only (`site:` fallback, French)

```
site:[COMPETITOR_SITE] ("étude de cas" OR "témoignage client") [TARGET_INDUSTRY]
site:[COMPETITOR_SITE] ("ils nous font confiance" OR "nos clients")
"alternative à [COMPETITOR]" [TARGET_INDUSTRY]
"remplacé [COMPETITOR]" [TARGET_INDUSTRY]
"comparatif [COMPETITOR]" [TARGET_INDUSTRY] [COUNTRY]
```

#### Plain terms (source CLIs, Arabic)

```
عملاء [COMPETITOR]
[COMPETITOR] دراسة حالة
بديل [COMPETITOR]
```

#### WebSearch-only (`site:` fallback, Arabic)

```
site:[COMPETITOR_SITE] "دراسة حالة" OR "قصص نجاح" [TARGET_INDUSTRY]
site:[COMPETITOR_SITE] "يثقون بنا" OR "عملاؤنا"
"بديل [COMPETITOR]" [TARGET_INDUSTRY]
"انتقلنا من [COMPETITOR]" [TARGET_INDUSTRY]
"مقارنة [COMPETITOR]" [TARGET_INDUSTRY] [COUNTRY]
```

## Query hygiene

- One concept per query. Add one location term, not five.
- Prefer queries that land on company-owned pages (about, careers, news).
- Drop results that are aggregators or directories as the "website". Search for the company by name to find its own site.
- Exclude sites and companies already in `02-ideal-customer-profile.md` (customers, competitors, partners).
- Prefer the last 90 days for signal queries. Add the year or a recent month to news queries.
- Do not search for or collect personal email addresses. Contacts come later, from the company's own pages, in `/pitch`.
