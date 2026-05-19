<!--
MIT License - OMNISCIENT Vault Template
Copyright (c) 2099 OMNISCIENT Vault Contributors
Permission is hereby granted, free of charge, to any person obtaining a copy of this template.
-->
---
tags: [dossier, briefing]
aliases: ["BLUF Dossier", "Cycle Dossier"]
cycle: <CUSTOMIZE-YYYY-MM-DD-am-or-pm>
prior_cycle: <CUSTOMIZE-YYYY-MM-DD-am-or-pm or "none">
posture: NORMAL                       # NORMAL | ELEVATED | HIGH | CRITICAL
p1_count: 0
p2_count: 0
p3_count: 0
direct_disclosures: 0                  # advisories naming your org directly
generator: <CUSTOMIZE-author-or-pipeline-id>
ingested_entries: 0
classification: TLP:GREEN              # TLP:GREEN | TLP:AMBER | TLP:RED
linked_carry_overs: []
linked_campaigns: []
linked_actors: []
sources: []
pir: []                                # which PIRs informed this cycle
date_created: <CUSTOMIZE-YYYY-MM-DD>
last_updated: <CUSTOMIZE-YYYY-MM-DD>
template_version: 1.1
quality: A+
validation_status: draft
operator: <FILL IN>
---

# BLUF Dossier — Cycle <CUSTOMIZE-cycle-id>

**Posture:** <CUSTOMIZE> · **P1:** <N> · **Prior cycle:** <CUSTOMIZE> · **Next cycle ETA:** <FILL IN>

---

## 1. HEADER

- **Cycle:** <CUSTOMIZE>
- **Generator:** <CUSTOMIZE>
- **Author / operator:** <FILL IN>
- **Classification:** TLP:GREEN
- **Distribution:** <FILL IN — list distribution groups>

## 2. THREATCON

- **This cycle:** <NORMAL | ELEVATED | HIGH | CRITICAL>
- **Prior cycle:** <CUSTOMIZE>
- **Streak (cycles at non-NORMAL):** <N>
- **Trigger if elevated:** <one-line reason>

## 3. GEOPOLITICAL

- **Macro context (1 line):** <FILL IN — e.g., regulator activity, conflict-zone events, supply-chain disruption>
- **Sector implications:** <FILL IN>

## 4. PIR COVERAGE

| PIR | Status this cycle | Evidence source |
|---|---|---|
| PIR-1 — primary threats | <covered \| partial \| gap> | <link> |
| PIR-2 — evolution | | |
| PIR-3 — exposed surfaces | | |
| PIR-4 — capability diffusion | | |
| PIR-5 — insider risk | | |
| PIR-6 — supply chain | | |
| PIR-7 — detection gaps | | |

## 5. FEED HEALTH

| Feed | Status | Last successful pull |
|---|---|---|
| <feed-name> | green \| degraded \| down | <YYYY-MM-DD HH:MM> |

## 6. BLUF (3 lines)

1. <Line 1 — current threat stance with one-word anchor>
2. <Line 2 — primary movement>
3. <Line 3 — recommended action>

## 7. ASSUMPTIONS REGISTER

| KA-# | Assumption | Invalidation indicator | Status |
|---|---|---|---|
| KA-1 | <FILL IN> | <FILL IN> | confirmed \| partial \| invalidated |

## 8. I&W MATRIX (indicators & warnings)

| Indicator | Threshold | Observed this cycle | Action if triggered |
|---|---|---|---|
| <FILL IN> | <FILL IN> | yes \| no | <FILL IN> |

## 9. METRICS

- Threats touched: <N>
- Surfaces updated: <N>
- New advisories ingested: <N>
- Carry-overs advanced: <N>
- Carry-overs closed: <N>
- Direct disclosures: <N>

## 10. P1 ITEMS (FULL)

| # | Title | Actor | Surface | Status | Owner | Deadline |
|---|---|---|---|---|---|---|
| 1 | <FILL IN> | | | open | | |

## 11. P1 ITEMS (CONDENSED)

- P1-01: <one-line>
- P1-02: <one-line>

## 12. P2 ITEMS

| # | Item | Reason P2 | Disposition |
|---|---|---|---|
| 1 | <FILL IN> | | monitor \| elevate \| defer |

## 13. CAMPAIGN TRACKER

| Campaign | Tier | Status | Last observed |
|---|---|---|---|
| <CAMP-ID> | tier-N | active-sustained | <YYYY-MM-DD> |

## 14. ADVERSARY PROFILES (updated this cycle)

- [[../04-Library/threat-actors/<actor>|<actor-id>]] — <delta in one line>

## 15. THREAT LANDSCAPE

<2–4 paragraph narrative. Plain language. Use calibrated terms only.>

## 16. ATT&CK COVERAGE

| ATT&CK technique | Observed this cycle | Detection status |
|---|---|---|
| T<NNNN> | yes \| no | covered \| partial \| gap |

## 17. RISK MATRIX

| Risk | Likelihood | Impact | Trend |
|---|---|---|---|
| <FILL IN> | low \| med \| high | low \| med \| high | up \| flat \| down |

## 18. DETECTION COVERAGE

<Summary of gaps identified, hand-off candidates for blue team.>

## 19. RED TEAM QUEUE

| Item | Source | Suggested test |
|---|---|---|
| <FILL IN> | <advisory \| campaign> | <one-line plan> |

## 20. P3 SAMPLE

- P3-01: <one-line — promotion candidate>

## 21. WATCHLIST

| Watch-ID | Subject | Watch until | Trigger |
|---|---|---|---|
| W-NN | <FILL IN> | <YYYY-MM-DD> | <FILL IN> |

## 22. ACTION ITEMS

| AI-# | Action | Owner | Due | Priority |
|---|---|---|---|---|
| AI-NN | <FILL IN> | | | P0 \| P1 \| P2 \| P3 |

## 23. COLLECTION REQS

- <FILL IN — gaps to fill in next collection cycle>

## 24. CROSS-CYCLE PATTERNS

- Pattern sustained ≥2 cycles: <FILL IN — campaign candidate>

## 25. META-INTEL

- <Reflexive observations: feed quality, analyst load, false-positive rate>

## 26. ANALYST NOTES

<Free-form. Calibrated language preferred.>

## 27. IOC APPENDIX

```
# IPs
<FILL IN>
# Domains
<FILL IN>
# Hashes
<FILL IN>
```

## 28. TEAR LINE / VERBAL BRIEFING / FOOTER

**FOR OFFICIAL USE — TLP:GREEN**

> 90-second verbal: <one-paragraph script for executive briefing>

---

## Cross-references

- Prior dossier: [[<prior-dossier>]]
- Related campaigns: <FILL IN>
- Related advisories: <FILL IN>
