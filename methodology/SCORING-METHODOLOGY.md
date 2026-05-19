<!--
SPDX-License-Identifier: MIT
File: methodology/SCORING-METHODOLOGY.md
-->

# Composite Scoring Methodology

> **Purpose.** Define the deterministic composite score that the scoring API applies to every collection item. The score is what separates P1 / P2 / P3, what drives campaign clustering, and what makes "why is this on my desk" answerable by pointing at the math. Adopters customize the *inputs* (keyword lists, PIR weights); the *formula* is stable.

This document specifies the formula, the customization guides for `ORG_STACK_KEYWORDS` and `SECTOR_KEYWORDS`, the multiplicative bonuses, the decay factors, the secondary-acquisition penalty, and the `INFRA-adjusted` vs `nominal` score distinction.

---

## 1. Base composite formula

```
nominal_score = (
      pir_weight              * 1.00            # PIR alignment
    + source_reliability      * 0.25            # Admiralty rating mapped to 0.0–1.0
    + corroboration_factor    * 0.15            # log-scaled corroborator count
    + active_exploitation     * 0.30            # 1.0 if actively exploited; else 0.0
    + sector_relevance        * 0.20            # 1.0 sector match; 0.5 adjacency; 0.0 unrelated
    + org_stack_relevance     * 0.10            # 1.0 if item touches declared stack vendor
)
```

The base score is a weighted sum bounded in `[0, ~1.5]` before multipliers. Adopters MAY add component weights up to four custom factors (each ≤ 0.20), but the **sum of base weights must not exceed 2.00**.

### Component definitions

| Component             | Mapping                                                                                       |
|-----------------------|-----------------------------------------------------------------------------------------------|
| `pir_weight`          | The weight of the highest-weighted PIR the item answers (see `PIR-METHODOLOGY.md`).           |
| `source_reliability`  | Admiralty letter+number mapped: A1→1.0, A2→0.85, B2→0.65, B3→0.50, C3→0.30, D3→0.10.          |
| `corroboration_factor`| `min(1.0, log2(N+1) / 3)` where `N` = independent sources. 1 source→0.33, 3→0.67, 7→1.0.       |
| `active_exploitation` | 1.0 if the item documents in-the-wild exploitation OR is on a public KEV/Catalog; else 0.0.    |
| `sector_relevance`    | 1.0 if item names your sector; 0.5 if it names an adjacency; 0.0 otherwise.                   |
| `org_stack_relevance` | 1.0 if the item names a vendor / product in `ORG_STACK_KEYWORDS`; else 0.0.                   |

### Composite priority bands (pre-multiplier)

| Band | Range          | Treatment                                |
|------|----------------|------------------------------------------|
| P1   | `≥ 0.75`       | Full treatment in dossier Section 10     |
| P2   | `0.45 – 0.74`  | Condensed treatment in dossier Section 12 |
| P3   | `< 0.45`       | Long-tail sample in dossier Section 20    |

P1 promotion is also automatic for items where `active_exploitation = 1.0` AND `org_stack_relevance = 1.0`, regardless of the computed score.

---

## 2. `ORG_STACK_KEYWORDS` customization

`ORG_STACK_KEYWORDS` is the operator-specific list of vendor / product / technology names that constitute their actual production environment. It is the dial that converts a generic security feed into operator-relevant intel.

### 2.1 What to include

| Category                  | Examples (illustrative slot names, fill with your real vendors)  |
|---------------------------|------------------------------------------------------------------|
| Identity provider         | IdP vendor, MFA vendor, SSO product                              |
| Endpoint security         | EDR vendor, EPP vendor, AV vendor                                |
| Perimeter / edge          | Firewall vendor, SSLVPN vendor, ZTNA vendor                      |
| Cloud platform            | Hyperscaler tenant, container-runtime, IaC tooling               |
| Productivity / collab     | Email tenant, document platform, chat platform                   |
| Data / database           | Database vendors, analytics platforms, data warehouses           |
| Application platform      | App-server vendor, web-server vendor, API gateway                |
| Developer toolchain       | SCM platform, CI/CD vendor, package registries                   |
| Vendor support tools      | Helpdesk platform, ITSM platform, RMM, remote-access tools       |

### 2.2 What NOT to include

- Generic terms (`AD`, `SSO`, `VPN`) — too broad; they over-tag.
- End-of-life products you no longer run — they pollute the signal.
- Aspirational products (planned but not deployed) — wait until they're production.

### 2.3 Format

Keywords are stored in `config/keywords.yaml`:

```yaml
org_stack_keywords:
  - vendor_a                  # case-insensitive substring match
  - product_b_family          # matches product_b, product_b_pro, etc.
  - acronym_c                 # require word-boundary; configure as regex if needed
```

The scoring layer applies word-boundary matching for keywords ≤ 4 characters to avoid false hits.

### 2.4 Maintenance

- Quarterly review by the analyst lead.
- Adds and removes logged in `config/keywords-changelog.md`.
- After every keyword change, the next two cycles run a parallel-scoring report to detect over- or under-tagging.

---

## 3. `SECTOR_KEYWORDS` customization

`SECTOR_KEYWORDS` is the operator's sector + adjacency list. It powers `sector_relevance`. Five starter presets ship out of the box.

### 3.1 Preset: Financial services

```yaml
sector_keywords:
  match_1.0:
    - bank
    - insurer
    - investment
    - asset management
    - broker-dealer
    - retirement
    - fintech
    - payment processor
  match_0.5:
    - regulator
    - exchange
    - clearing
    - custody
    - rating agency
```

### 3.2 Preset: Healthcare

```yaml
sector_keywords:
  match_1.0:
    - hospital
    - health system
    - payer
    - health insurer
    - pharma
    - biotech
    - clinical research
  match_0.5:
    - medical device
    - HHS
    - FDA
    - HIE
    - telehealth
```

### 3.3 Preset: Defense industrial base

```yaml
sector_keywords:
  match_1.0:
    - defense contractor
    - prime contractor
    - aerospace
    - DOD
    - DCSA
  match_0.5:
    - federal civilian
    - intelligence community
    - cleared facility
    - export-controlled
```

### 3.4 Preset: Tech / SaaS

```yaml
sector_keywords:
  match_1.0:
    - SaaS
    - cloud provider
    - hyperscaler
    - software vendor
    - open source maintainer
  match_0.5:
    - MSP
    - MSSP
    - ISV
    - hosting provider
```

### 3.5 Preset: Manufacturing

```yaml
sector_keywords:
  match_1.0:
    - manufacturer
    - industrial
    - factory
    - OT
    - ICS
    - SCADA
  match_0.5:
    - logistics
    - supply chain
    - integrator
    - utility
```

### 3.6 Match precedence

A `match_1.0` hit dominates any `match_0.5` hit in the same item. Multiple `match_1.0` hits do not stack — the value is capped at `1.0`.

---

## 4. Multiplicative bonuses

After the base sum is computed, multiplicative bonuses adjust for high-confidence escalators. Bonuses **multiply**, they do not add.

| Bonus                                         | Multiplier | Trigger                                                                                         |
|-----------------------------------------------|------------|-------------------------------------------------------------------------------------------------|
| Org-stack vendor named                        | × 1.5      | Any keyword in `ORG_STACK_KEYWORDS` matches the item title or body                              |
| Active exploitation evidence                  | × 1.3      | Item documents in-the-wild exploitation, added to CISA KEV in window, or PoC released + observed weaponization |

Stacking rule: if both bonuses apply, multiply sequentially (`× 1.5` then `× 1.3`), yielding an effective `× 1.95`. The composite score may therefore exceed `1.5` post-multiplier; this is intentional and produces the `score ≥ 1.35` threshold used by THREATCON re-escalation tests (see `THREATCON-METHODOLOGY.md`).

---

## 5. Decay factors

Decay factors **multiply** the score downward when the item exhibits noise patterns.

| Decay                                | Multiplier | Trigger                                                                                  |
|--------------------------------------|------------|------------------------------------------------------------------------------------------|
| Commemorative-day / awareness post   | × 0.85     | Item is an "X awareness day", anniversary roundup, retrospective without new content     |
| Newsletter roundup / aggregator      | × 0.85     | Item is a digest pointing to other items already in the corpus (avoids triple-counting)  |

If both decays apply, multiply sequentially. Decays apply *after* multiplicative bonuses, so a high-score item is not dragged below P1 by aggregator status alone — but a low-score aggregator-only item is correctly suppressed.

---

## 6. Secondary-acquisition penalty

When an item enters the corpus from a downstream republisher rather than the primary disclosure, a penalty applies:

| Acquisition pattern               | Penalty multiplier |
|-----------------------------------|--------------------|
| Single republisher, no primary    | × 0.85             |
| Two republishers, no primary      | × 0.92             |
| Primary source present            | × 1.00 (no penalty) |

The penalty encourages collection breadth — it rewards items where the primary disclosure source (vendor advisory, CSIRT bulletin, researcher writeup) is in the corpus alongside derivative coverage. It also defangs hype cycles where ten outlets restate one B-rated rumor.

Implementation note: the scoring API determines `acquisition_pattern` by checking the corpus for an A-rated source with overlapping entities (CVE, actor, malware family) and matching pubDate ±48h.

---

## 7. INFRA-adjusted score vs nominal score

Both values are emitted per item.

- `nominal_score` — the score as computed above; used for P1/P2/P3 banding.
- `infra_adjusted_score` — `nominal_score × (1 − INFRA_penalty)`; used as a **confidence band**, never to demote an item across the P1/P2/P3 boundary.

`INFRA_penalty` is the same value used in `THREATCON-METHODOLOGY.md`:

| INFRA state                                  | Penalty |
|----------------------------------------------|---------|
| Feeds nominal (<5% offline)                  | 0.00    |
| 5–10% offline                                | 0.03    |
| 10–20% offline                               | 0.05    |
| >20% offline OR API delta cap with >15% under-sample | 0.07 |

The dossier reports both values in Section 9 (METRICS) and may surface `nominal Δ infra_adjusted` for individual P1 items if the gap is wide enough to affect interpretation.

---

## 8. Worked example (illustrative placeholders)

```
Item: "CVE-YYYY-NNNNN — exploitation observed in <sector>; vendor X advisory"
Inputs:
  pir_match: PIR-3 (weight 0.15)
  source: vendor advisory (A2)  → source_reliability = 0.85
  corroboration: 4 independent sources → corroboration_factor = 0.77
  active_exploitation: yes → 1.0
  sector_relevance: 1.0 (sector named in CISA bulletin)
  org_stack_relevance: 1.0 (vendor X in ORG_STACK_KEYWORDS)

base = (0.15 * 1.00) + (0.85 * 0.25) + (0.77 * 0.15) + (1.0 * 0.30) + (1.0 * 0.20) + (1.0 * 0.10)
     = 0.150 + 0.213 + 0.116 + 0.300 + 0.200 + 0.100
     = 1.079

multipliers:
  org_stack: × 1.5  → 1.619
  active_exploitation: × 1.3 → 2.105

decays:
  none → × 1.00 → 2.105

acquisition penalty:
  primary present → × 1.00 → 2.105

nominal_score   = 2.105
infra_penalty   = 0.05 (10–20% feeds offline)
infra_adjusted  = 2.105 × (1 − 0.05) = 2.000

Band: P1 (score ≥ 0.75); meets THREATCON re-escalation single-cycle-intensity test (≥ 1.35).
```

---

## 9. Audit & calibration

- Every scoring change (formula, component weight, multiplier value) is logged in `config/scoring-changelog.md`.
- A monthly scoring audit re-scores the prior month's corpus with the current formula and compares P1/P2/P3 distribution shift.
- Any formula change > 5% impact on the prior-month distribution triggers a one-cycle parallel run before adoption.
- The scoring API exposes per-item component breakdowns so that "why is this P1?" is always answerable in one line.

> The score is the contract between collection and triage. It must be deterministic, inspectable, and tunable in a single config file. If you can't reproduce a score from the JSON inputs, the scoring layer has a bug.
