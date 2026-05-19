<!--
MIT License - OMNISCIENT Vault Template
-->
---
tags: [campaign]
aliases: []
campaign_id: CAMP-<CUSTOMIZE-YYYY-NNN>
tier: <CUSTOMIZE>                   # tier-1 | tier-2 | tier-3 | tier-4
status: active-expanding             # active-expanding | active-sustained | dormant | closed
primary_actor: <CUSTOMIZE>
primary_objective: <CUSTOMIZE>
first_observed: <CUSTOMIZE-YYYY-MM-DD>
last_observed: <CUSTOMIZE-YYYY-MM-DD>
confidence: 0.7
linked_actors: []
linked_techniques: []
linked_malware: []
linked_advisories: []                # CTI-NNNN IDs from 01-Advisory-Ingestion
linked_carry_overs: []
sources: []
pir: []
date_created: <CUSTOMIZE-YYYY-MM-DD>
last_updated: <CUSTOMIZE-YYYY-MM-DD>
template_version: 1.1
quality: A+
validation_status: draft
---

# Campaign — <CUSTOMIZE-campaign-name>

**ID:** <CUSTOMIZE> · **Tier:** <CUSTOMIZE> · **Status:** <CUSTOMIZE> · **Primary actor:** [[<actor-link>]]

## One-line summary

<FILL IN — what this campaign is, in one sentence.>

## Promotion gate — verify all four

- [ ] Pattern appears in ≥2 cycle dossiers
- [ ] ≥2 independent sources corroborate
- [ ] Primary actor named with confidence ≥0.5
- [ ] ≥1 technique linkable from `04-Library/techniques/`

## Timeline

| Date | Event | Source |
|---|---|---|
| <FILL IN> | first observation | <link> |
| <FILL IN> | corroborating report | <link> |
| <FILL IN> | escalation / new vector | <link> |

## Techniques observed

| ATT&CK ID | Description | Detection status |
|---|---|---|
| T<NNNN> | <FILL IN> | covered \| partial \| gap |

## Targeted sectors / geographies

- <FILL IN>

## Indicators (rolled up — full IOCs in linked advisories)

- IP / domain patterns: <FILL IN>
- File hashes (representative): <FILL IN>
- TLS / network signatures: <FILL IN>

## Analytic judgment (ICD-203)

> We assess it is **<calibrated-term>** that this campaign <FILL IN>.
> Basis: <one-line>. Invalidation indicator: <one-line>.

## Linked advisories

- [[<advisory-link-1>|CTI-NNNN]]
- [[<advisory-link-2>|CTI-NNNN]]

## Cross-references

- Primary actor profile: [[<actor-link>]]
- Related campaigns: <FILL IN>
