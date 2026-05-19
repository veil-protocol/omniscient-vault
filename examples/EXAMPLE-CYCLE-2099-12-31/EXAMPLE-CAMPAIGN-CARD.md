---
tags: [campaign, example, synthetic]
aliases: ["EXAMPLE Campaign CAMP-2099-001"]
campaign_id: CAMP-2099-001
tier: tier-2
status: active-sustained
primary_actor: ACTOR-EXAMPLE-1
primary_objective: "Rapid weaponisation of edge-perimeter CVEs against synthetic-vertical insurance carriers."
first_observed: 2099-08-12
last_observed: 2099-12-31
confidence: 0.75
linked_actors: ["[[EXAMPLE-THREAT-ACTOR-PROFILE|ACTOR-EXAMPLE-1]]"]
linked_techniques: [T1190, T1133]
linked_malware: [MAL-EXAMPLESTEAL]
linked_advisories: [CTI-9001]
linked_carry_overs: [CO-EXAMPLE-12]
sources:
  - "https://example.invalid/vendor-advisory/CVE-2099-99999"
  - "https://example.invalid/cert-bulletin/2099-12-30"
  - "https://example.invalid/researcher-blog/2099-12-29"
pir: [PIR-1, PIR-2, PIR-3]
date_created: 2099-12-31
last_updated: 2099-12-31
template_version: 1.1
quality: A+
validation_status: documented-only
---

# EXAMPLE Campaign — Edge-Perimeter Weaponisation by ACTOR-EXAMPLE-1

**ID:** CAMP-2099-001 · **Tier:** tier-2 · **Status:** active-sustained · **Primary actor:** [[EXAMPLE-THREAT-ACTOR-PROFILE|ACTOR-EXAMPLE-1]]

## One-line summary

ACTOR-EXAMPLE-1 has demonstrated a sustained pattern of rapid (median 12 day)
weaponisation of edge-perimeter CVEs targeting mid-market insurance carriers in
the synthetic-example vertical.

## Promotion gate — verify all four

- [x] Pattern appears in ≥2 cycle dossiers (3 prior cycles in Aug, Oct, Dec 2099)
- [x] ≥2 independent sources corroborate (synthetic vendor + CERT + researcher)
- [x] Primary actor named with confidence ≥0.5 (ACTOR-EXAMPLE-1 at 0.75)
- [x] ≥1 technique linkable from `04-Library/techniques/` (T1190)

## Timeline

| Date | Event | Source |
|---|---|---|
| 2099-08-12 | First observation: edge-VPN CVE weaponised in 11 days | synthetic vendor advisory |
| 2099-10-04 | Second observation: edge-load-balancer CVE weaponised in 13 days | synthetic CERT bulletin |
| 2099-12-29 | Researcher-blog hypothesis on pre-disclosure scanning | synthetic researcher blog |
| 2099-12-30 | CVE-2099-99999 disclosed in Example Edge Gateway | synthetic vendor advisory |
| 2099-12-31 | Promoted to campaign card | internal (this dossier) |

## Techniques observed

| ATT&CK ID | Description | Detection status |
|---|---|---|
| T1190 | Exploit Public-Facing Application | partial |
| T1133 | External Remote Services | gap |

## Targeted sectors / geographies

- Synthetic insurance vertical (mid-market carriers)
- North American geography (representative; synthetic)

## Indicators (rolled up)

- IP / domain patterns: ACTOR-EXAMPLE-1 historical scanning blocks (see linked advisories for current ranges)
- File hashes (representative): MAL-EXAMPLESTEAL family (see [[malware library entry]])
- TLS / network signatures: synthetic JA3 published in researcher blog 2099-12-29

## Analytic judgment (ICD-203)

> We assess it is **very likely** that ACTOR-EXAMPLE-1 will weaponise
> CVE-2099-99999 within 14 days of disclosure. Basis: 3 prior weaponisations in
> 2099 at median 12 days, low variance. Invalidation indicator: no exploitation
> report observed in 30 days post-disclosure.

## Linked advisories

- [[EXAMPLE-ADVISORY-INGESTION|CTI-9001]] — CVE-2099-99999 disclosure

## Cross-references

- Primary actor profile: [[EXAMPLE-THREAT-ACTOR-PROFILE|ACTOR-EXAMPLE-1]]
- Related SEED memo: [[EXAMPLE-STRATEGIC-MEMO-SEED|MEMO-2099-007]]
- Carry-over: CO-EXAMPLE-12
