---
tags: [threat-actor, example, synthetic]
aliases: ["Example Bears", "ACTOR-EXAMPLE-1"]
actor_id: ACTOR-EXAMPLE-1
tier: tier-2
motivation: financial
origin: unknown
first_observed: 2099-03-22
last_observed: 2099-12-31
confidence: 0.75
linked_techniques: [T1190, T1133, T1078]
linked_malware: [MAL-EXAMPLESTEAL]
linked_campaigns: ["[[EXAMPLE-CAMPAIGN-CARD|CAMP-2099-001]]"]
linked_advisories: [CTI-9001]
sources:
  - "https://example.invalid/vendor-advisory/CVE-2099-99999"
  - "https://example.invalid/cert-bulletin/2099-12-30"
  - "https://example.invalid/researcher-blog/2099-12-29"
pir: [PIR-1, PIR-2]
date_created: 2099-04-01
last_updated: 2099-12-31
template_version: 1.1
quality: A+
validation_status: documented-only
---

# Threat Actor — ACTOR-EXAMPLE-1 ("Example Bears")

**Tier:** tier-2 · **Motivation:** financial · **First observed:** 2099-03-22

## Aliases

- Example Bears
- ExBear-01 (internal label)
- SyntheticGroup-9 (synthetic-vendor naming)

## One-paragraph summary

ACTOR-EXAMPLE-1 ("Example Bears") is a financially-motivated threat actor
cluster that has been tracked since early 2099. The cluster specialises in
rapid weaponisation of edge-perimeter vulnerabilities (median 12 days from
public disclosure to in-the-wild exploitation) and primarily targets mid-market
insurance carriers in the synthetic-example vertical. They are notable for
disciplined operational cadence and a consistent toolkit centred on
MAL-EXAMPLESTEAL.

## Motivation and objectives

- Primary motivation: financial (extortion-via-exfiltration pattern observed)
- Secondary objective: data brokerage on dark-web forums

## Capability assessment

| Dimension | Level | Notes |
|---|---|---|
| Initial access | high | Consistent edge-perimeter weaponisation |
| Persistence | medium | Standard scheduled-task and service-creation patterns |
| Privilege escalation | medium | Off-the-shelf privesc; no novel techniques observed |
| Lateral movement | medium | SMB + RDP, predictable |
| Exfiltration | high | MAL-EXAMPLESTEAL custom exfil protocol over HTTPS |
| OPSEC discipline | high | Infrastructure rotated every 14–21 days |

## Tradecraft (TTPs)

| ATT&CK ID | Technique | First seen |
|---|---|---|
| T1190 | Exploit Public-Facing Application | 2099-03-22 |
| T1133 | External Remote Services | 2099-06-04 |
| T1078 | Valid Accounts | 2099-08-12 |

## Toolkit (malware / utilities)

- MAL-EXAMPLESTEAL — primary stealer / exfil tool (used in all 3 prior weaponisations)

## Notable campaigns

- [[EXAMPLE-CAMPAIGN-CARD|CAMP-2099-001]] — Edge-perimeter weaponisation against synthetic-vertical insurance carriers

## Target sectors / geographies

- Mid-market insurance (synthetic vertical)
- North American geography (representative; synthetic)

## Recent activity (rolling 90 days)

| Date | Activity | Source |
|---|---|---|
| 2099-10-04 | Weaponised edge-load-balancer CVE in 13 days | synthetic CERT bulletin |
| 2099-12-29 | OSINT chatter on insurance-vertical edge targets | synthetic researcher blog |
| 2099-12-30 | Inferred targeting given CVE-2099-99999 disclosure | synthetic vendor advisory |

## Analytic judgment (ICD-203)

> We assess it is **very likely** that ACTOR-EXAMPLE-1 retains a 10-to-14-day
> exploitation cadence on edge-perimeter CVEs against the synthetic insurance
> vertical, and **likely** that they will weaponise CVE-2099-99999 within 14
> days. Basis: 3 observations in 2099 with median 12-day cadence and low
> variance. Invalidation indicator: no exploitation observed in 30 days
> post-CVE-2099-99999 disclosure.

## Cross-references

- Linked techniques: T1190, T1133, T1078
- Linked malware: MAL-EXAMPLESTEAL
- Linked campaigns: [[EXAMPLE-CAMPAIGN-CARD|CAMP-2099-001]]
- Linked SEED memo: [[EXAMPLE-STRATEGIC-MEMO-SEED|MEMO-2099-007]]
