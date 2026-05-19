<!--
MIT License - OMNISCIENT Vault Template
-->
---
tags: [advisory, ingestion]
aliases: []
cti_id: CTI-<CUSTOMIZE-NNNN>
ingest_date: <CUSTOMIZE-YYYY-MM-DD>
grade: <CUSTOMIZE>                  # Admiralty: A1 | A2 | B2 | B3 | C3 | D4
relevance: <CUSTOMIZE>              # tier-1 | tier-2 | tier-3 | tier-4 | reference-only
freshness_ttl_days: <CUSTOMIZE>     # 7 | 30 | 90 | 365
source_admiralty: <CUSTOMIZE>       # A | B | C | D
corroboration_count: 0
linked_actors: []                   # [[wiki-links]] to 04-Library/threat-actors
linked_techniques: []
linked_malware: []
linked_carry_overs: []
linked_campaigns: []
sources: []
pir: []                             # PIR-1..7 relevance
action_status: open                 # open | done | n/a
priority: P3                        # P0 | P1 | P2 | P3
action: ""                          # one-line action this advisory triggers
owner: ""
due: <CUSTOMIZE-YYYY-MM-DD>
date_created: <CUSTOMIZE-YYYY-MM-DD>
last_updated: <CUSTOMIZE-YYYY-MM-DD>
template_version: 1.1
quality: A+
validation_status: draft
---

# <CUSTOMIZE — Advisory Title>

**Ingest:** <CUSTOMIZE> · **Grade:** <CUSTOMIZE> · **Relevance:** <CUSTOMIZE> · **TTL:** <CUSTOMIZE> days

## What happened

<FILL IN — 2 to 4 sentences. Facts only. Analytic judgment goes below.>

## Sources

| Source | Reliability | Credibility | URL |
|---|---|---|---|
| <vendor / CERT / outlet> | A \| B \| C \| D | 1 \| 2 \| 3 | <url> |
| <secondary> | | | <url> |

**Corroboration count:** <number of independent A/B-rated sources>

## Exposure assessment

- **Applicability:** DIRECT \| INDIRECT \| NONE \| UNKNOWN
- **Affected stack / vendor:** <FILL IN>
- **In-scope surface:** [[<surface-link>|SURF-NN]]
- **Estimated exposure:** <FILL IN — qualitative or quantitative>

## Recommended actions

| # | Action | Owner | Deadline | Tier |
|---|---|---|---|---|
| 1 | <FILL IN> | | | P0 \| P1 \| P2 \| P3 |

## Analytic judgment (ICD-203 calibrated)

> We assess it is **<almost certain \| very likely \| likely \| roughly even \| unlikely \| very unlikely \| remote>**
> that <FILL IN>. Basis: <one-line>. Invalidation indicator: <one-line observable>.

## Key assumptions (KAC)

| KA-# | Assumption | Invalidation indicator |
|---|---|---|
| KA-1 | <FILL IN> | <FILL IN> |

## Cross-references

- Linked carry-overs: <FILL IN>
- Linked campaigns: <FILL IN>
- Linked actors: <FILL IN>
- Linked CVEs: <FILL IN>
- Linked PIRs: <FILL IN>
