---
tags: [strategic-memo, seed, example, synthetic]
aliases: ["EXAMPLE SEED Memo MEMO-2099-007"]
memo_id: MEMO-2099-007
type: SEED
thesis: "ACTOR-EXAMPLE-1 selects targets pre-disclosure by enumerating public-internet infrastructure 30 to 90 days before vendor advisory publication."
invalidation_indicator: "Two consecutive edge-perimeter CVEs disclosed during the next quarter where targets show no pre-disclosure scanning signature from ACTOR-EXAMPLE-1 infrastructure."
confidence: 0.45
linked_campaigns: ["[[EXAMPLE-CAMPAIGN-CARD|CAMP-2099-001]]"]
linked_actors: ["[[EXAMPLE-THREAT-ACTOR-PROFILE|ACTOR-EXAMPLE-1]]"]
linked_techniques: []
sources:
  - "https://example.invalid/researcher-blog/2099-12-29"
  - "https://example.invalid/cert-bulletin/2099-12-30"
pir: [PIR-2, PIR-4]
status: draft
classification: TLP:GREEN
date_created: 2099-12-31
last_updated: 2099-12-31
template_version: 1.1
quality: A+
validation_status: hypothesis
---

# EXAMPLE SEED Memo — Pre-Disclosure Target Selection by ACTOR-EXAMPLE-1

**Status:** draft · **Confidence:** 0.45 · **Classification:** TLP:GREEN

## Thesis (one sentence — must be falsifiable)

> ACTOR-EXAMPLE-1 selects targets pre-disclosure by enumerating public-internet
> infrastructure 30 to 90 days before vendor advisory publication.

## Invalidation indicator (one sentence)

> Two consecutive edge-perimeter CVEs disclosed during the next quarter where
> targets show no pre-disclosure scanning signature from ACTOR-EXAMPLE-1
> infrastructure.

## Why this matters (3 bullets max)

- If true, we have a 30-to-90-day **lead-time** indicator that could reposition
  detection from reactive (post-disclosure) to predictive.
- If true, our SBOM and external-attack-surface management programs become
  primary defensive instruments rather than secondary.
- If true, the cycle-delta brief should add a "pre-disclosure scanning summary"
  panel to surface the indicator regularly.

## Evidence (preliminary)

| Source | Type | Supports / contradicts | Strength |
|---|---|---|---|
| Synthetic researcher blog (2099-12-29) | OSINT | supports | weak (single source) |
| Internal observation: 2 of 3 prior ACTOR-EXAMPLE-1 weaponisations had pre-disclosure scanning correlations | primary | supports | moderate (small n) |
| Synthetic CERT bulletin notes "rapid weaponisation" but does not address pre-disclosure | OSINT | neutral | n/a |

## Open questions to chase before promoting to strategic memo

- [ ] Can we obtain timestamped scan logs from 3+ external Acme Insurance Inc. perimeters for the past 12 months?
- [ ] Does ACTOR-EXAMPLE-1's known scanning infrastructure (per OSINT) overlap with the IP ranges observed in our retrospective hunt?
- [ ] Is the 30-to-90-day window consistent across all 3 prior weaponisations, or is the variance much larger?
- [ ] Are there confounding explanations (e.g., the scanning is a routine ACTOR-EXAMPLE-1 baseline activity unrelated to target selection)?

## Promotion checklist (SEED → strategic)

- [ ] ≥3 independent A/B-rated sources
- [ ] Invalidation indicator monitored ≥1 cycle without trigger
- [ ] At least one peer review on the thesis sentence
- [ ] Linked to ≥1 PIR (currently linked to PIR-2, PIR-4)

## Cross-references

- Related dossier: [[EXAMPLE-DOSSIER-2099-12-31]]
- Related campaign: [[EXAMPLE-CAMPAIGN-CARD|CAMP-2099-001]]
- Related actor: [[EXAMPLE-THREAT-ACTOR-PROFILE|ACTOR-EXAMPLE-1]]
