<!--
SPDX-License-Identifier: MIT
File: methodology/THREATCON-METHODOLOGY.md
-->

# THREATCON Methodology

> **Purpose.** Define the composite threat-condition score the dossier publishes each cycle, the band thresholds, the streak-tracking semantics, and the sustained-watch escalation that converts time-at-elevated into a tier-set action.

THREATCON is a *number every reader can act on*. It is computed deterministically from indicator weights so two analysts running the same inputs produce the same band.

---

## 1. The composite formula

```
THREATCON_composite = Σ ( indicator_weight × indicator_state )

where:
  indicator_state ∈ {0.0, 0.5, 1.0}
    0.0  = UNLIT  — no evidence in window
    0.5  = PARTIAL — partial evidence (single source, ambiguous, or threshold not reached)
    1.0  = LIT     — threshold met, evidence corroborated

indicator weights MUST sum to 1.00 across the indicator set
```

The default indicator set (5 indicators) is opinionated. Adopters may extend it (up to 10) provided the weights still sum to 1.00.

### Default indicators

| #  | Indicator                                                                    | Weight | LIT trigger                                                                                  |
|----|-------------------------------------------------------------------------------|--------|----------------------------------------------------------------------------------------------|
| 1  | Active exploitation of perimeter / edge tech in your sector                 | 0.30   | Any CVE in CISA KEV affecting your declared `org_stack_keywords` + sector-targeting evidence |
| 2  | Nation-state targeting of identity / cloud infrastructure in your sector    | 0.25   | Named APT activity against IdP/IAM/cloud-tenant in sector or adjacency                       |
| 3  | Three or more threat vectors active simultaneously against your sector       | 0.20   | ≥3 of {ransomware, phishing/vishing, exploit, IAB chatter, leak-site}                        |
| 4  | Targeted activity against your organization (internal telemetry)             | 0.15   | Internal telemetry hit — default `UNLIT` with note `check internal telemetry`                |
| 5  | Scanning of your infrastructure from known threat-actor IPs                  | 0.10   | Internal telemetry hit — default `UNLIT` with note `check internal telemetry`                |

Indicators 4 and 5 require operator-internal telemetry; without it they remain UNLIT and the dossier renders a standing action item to wire that telemetry in. The composite is still meaningful with only indicators 1–3 contributing (max 0.75 = upper-HIGH).

### INFRA-adjusted composite

When collection health is degraded, the dossier emits a **confidence penalty** (not a band shift):

```
INFRA_adjusted_composite = THREATCON_composite − INFRA_penalty

INFRA_penalty:
  0.00  feeds nominal (<5% offline)
  0.03  5–10% offline
  0.05  10–20% offline
  0.07  >20% offline OR API delta cap reached AND under-sample >15%
```

`THREATCON` (band) is computed from `THREATCON_composite`. The INFRA-adjusted value is reported alongside as a **confidence band** — never used to demote a band, only to advise the reader.

---

## 2. Band thresholds

| Band     | Composite range  | Meaning                                                                                       |
|----------|------------------|-----------------------------------------------------------------------------------------------|
| LOW      | `< 0.30`         | Baseline. Routine collection; no anomaly.                                                     |
| MEDIUM   | `0.30 – 0.49`    | Elevated background; one or two indicators partial or single LIT.                             |
| HIGH     | `0.50 – 0.74`    | Multi-indicator pressure; brief leadership; pre-stage incident response.                      |
| CRITICAL | `≥ 0.75`         | Catastrophic-class signal; tabletop trigger; CISO-pathway escalation; daily briefing cadence. |

Sub-bands `MEDIUM-ELEVATED`, `HIGH-ELEVATED`, `HIGH-LOW` may be emitted by the analyst as a narrative hint (e.g. `HIGH-ELEVATED (0.72)` means upper-HIGH band [0.70–0.74]). They never alter the categorical band.

### Re-escalation tests (HIGH → CRITICAL)

Holding HIGH does not automatically promote to CRITICAL. The dossier MUST evaluate at least these tests before promoting:

| Criterion                              | Test                                                                                  |
|----------------------------------------|---------------------------------------------------------------------------------------|
| Single-cycle intensity spike           | At least one P1 item with composite score ≥ 1.35 (post-multiplier)                    |
| Nation-state novel disclosure tier     | First-disclosure-class APT activity, not corroborative-class                          |
| Catastrophic org-direct event          | Org-named in P1 OR sector-peer 8-K materiality disclosure                             |
| Volume tempo anomaly                   | P1 count >2× the 30-day median for the cycle type                                     |

If **two or more** criteria PASS, recommend CRITICAL. If none pass, hold the band even if composite crept above 0.75 because of indicator weight rounding — instead, document the gap and re-evaluate next cycle.

---

## 3. Streak tracking

Every cycle records:

- `streak_consecutive_high_or_critical` — integer count of consecutive cycles at HIGH or CRITICAL band, reset to 0 when a cycle drops to MEDIUM or LOW.
- `streak_consecutive_critical` — integer count of consecutive cycles at CRITICAL.

Streak length is published in frontmatter and surfaced in Section 2 (THREATCON). Long streaks are diagnostic:

| Streak                          | Action                                                                                 |
|---------------------------------|----------------------------------------------------------------------------------------|
| HIGH ≥ 7 consecutive cycles     | Open a doctrine-review action item: is HIGH-band still meaningful, or is calibration drift? |
| HIGH ≥ 14 consecutive cycles    | Run a quarterly-retro calibration audit; consider compressing the HIGH band            |
| CRITICAL ≥ 3 consecutive cycles | Mandatory CISO-pathway escalation; tabletop trigger; consider operational tempo change |
| CRITICAL ≥ 7 consecutive cycles | Treat as standing-incident posture; daily executive briefing                           |

---

## 4. Sustainment watches (`W-NN`)

A **sustained-watch entry** opens whenever a single driver — a CVE, a named actor, a tradecraft pattern — contributes to the composite for ≥ 3 consecutive cycles without resolution. Each watch:

- Has a stable ID (`W-NN`, monotonic per month).
- Has an opened-on and last-touched timestamp.
- Has a 7-day TTL at HIGH or CRITICAL; if the watch sustains through that window, it auto-escalates to a **tier-set escalation** (a categorical, durable threat posture call, e.g. `tier-set: PERIMETER-VENDOR-CHRONIC`).

```mermaid
stateDiagram-v2
    [*] --> OPEN: driver appears 3 cycles in a row
    OPEN --> CARRY: not resolved this cycle
    CARRY --> CARRY: still not resolved (7d at HIGH/CRITICAL)
    CARRY --> TIER_SET: 7d sustained at HIGH or CRITICAL
    CARRY --> CLOSED: driver disappears or resolved
    TIER_SET --> CLOSED: doctrinal posture review closes the set
    CLOSED --> [*]
```

A `tier-set` is durable across cycles even when the underlying driver quiets — it represents a learned posture (e.g., "we now assume sustained chronic exposure to vendor-class X"), not an active alert. Tier-sets are reviewed quarterly.

---

## 5. De-escalation criteria

A band downgrade (HIGH → MEDIUM, CRITICAL → HIGH) requires:

1. **Two consecutive cycles** at the lower band's composite range, AND
2. **No active sustainment watch** at the higher band, AND
3. **Explicit downgrade rationale** documented in Section 2 of the dossier (the signed driver list shows which indicators dropped from LIT to UNLIT/PARTIAL).

A CRITICAL → MEDIUM downgrade in a single cycle is forbidden; band changes step through HIGH.

---

## 6. Worked example (illustrative — placeholders only)

```
Indicator 1 (active exploitation perimeter, w=0.30):         LIT (CVE-YYYY-NNNNN, vendor X, CISA KEV add, sector targeting evidence) → 0.30
Indicator 2 (nation-state identity targeting, w=0.25):       PARTIAL (single B2 source; W-12 carries) → 0.125
Indicator 3 (3+ concurrent vectors, w=0.20):                 LIT (ransomware + phishing + exploit) → 0.20
Indicator 4 (org-direct telemetry, w=0.15):                  UNLIT (no internal hit; standing action AI-RECURRING-04) → 0.00
Indicator 5 (scanning from APT IPs, w=0.10):                 UNLIT → 0.00

THREATCON_composite = 0.30 + 0.125 + 0.20 + 0.00 + 0.00 = 0.625
INFRA penalty (12% offline) = 0.05
INFRA_adjusted_composite = 0.625 − 0.05 = 0.575
Band: HIGH (range 0.50–0.74)
Streak: 4 (held HIGH since cycle N-3)
```

---

## 7. Governance and calibration

- **Indicator weights** are governed: changes require an analyst-lead memo and a one-cycle parallel-run.
- **Band thresholds** are governed: changes are exceptional and require a 30-day retro showing the bands are systematically miscalibrated for the operator's environment.
- **Composite math** is deterministic. If two analysts produce different composites for the same inputs, that is a bug — open an issue.
- **INFRA penalties** are a confidence advisory, not a band lever; analysts must never silently nudge the band to compensate for poor collection.

> THREATCON is a one-number summary. It cannot replace the full dossier, but it must always agree with the dossier — if the BLUF reads "almost certain catastrophic event" and the band is MEDIUM, the dossier is internally inconsistent and must be corrected before publication.
