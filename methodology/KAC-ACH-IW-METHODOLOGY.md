<!--
SPDX-License-Identifier: MIT
File: methodology/KAC-ACH-IW-METHODOLOGY.md
-->

# Structured Analytic Techniques: KAC, ACH, I&W

> **Purpose.** Define the three structured analytic techniques (SATs) that OMNISCIENT applies on every cycle: **Key Assumptions Check (KAC)**, **Analysis of Competing Hypotheses (ACH)**, and **Indicators & Warnings (I&W)**. These are not optional analytic accents; they are the audit trail that turns a news summary into an intelligence product.

This document also defines the **ICD-203 probability language** table and the **Admiralty A1–D3 source reliability matrix** that pervade every other methodology file.

---

## 1. Key Assumptions Check (KAC)

A Key Assumption is a load-bearing belief the analyst is operating *as if* true, that — if wrong — would invalidate one or more downstream judgments. The KAC discipline is to **register, corroborate, and graduate** these assumptions so they cannot quietly become unexamined doctrine.

### 1.1 Registration

Every assumption that appears in any BLUF, P1 assessment, or campaign tracker entry MUST be registered as a KAC entry. Each entry has:

| Field                 | Meaning                                                                          |
|-----------------------|----------------------------------------------------------------------------------|
| ID                    | `KA-NN` (monotonic per registry, never reused)                                   |
| Title                 | Short noun phrase (e.g., "sustained vendor-supply-chain compromise pattern")     |
| Statement             | One-sentence falsifiable claim                                                   |
| Confidence            | Calibrated probability term (see §4)                                             |
| Counter-evidence trigger | What evidence would falsify or invalidate this assumption                     |
| Status                | `CANDIDATE` → `REGISTERED` → `ESCALATED-VIA-CORROBORATION` → `SUSTAINED-PATTERN-CONFIRMED` |
| Corroborator count    | Number of independent sources / cycles supporting the assumption                 |
| Promotion-window start | When the current promotion-window opened                                        |

### 1.2 Status progression

```mermaid
stateDiagram-v2
    [*] --> CANDIDATE: first observation
    CANDIDATE --> REGISTERED: 2nd independent corroborator within 14d
    REGISTERED --> ESCALATED_VIA_CORROBORATION: ≥6 corroborators within 21d
    ESCALATED_VIA_CORROBORATION --> SUSTAINED_PATTERN_CONFIRMED: ≥12 corroborators over 21d AND pattern crosses cycles
    SUSTAINED_PATTERN_CONFIRMED --> [*]: graduation memo filed
    CANDIDATE --> [*]: 14d no 2nd source → expire
    REGISTERED --> [*]: 30d no 6th corroborator → archive
```

Promotion thresholds (`2 / 6 / 12`) are the defaults; adopters may tune them in `config/kac.yaml`. The discipline matters more than the numbers: each promotion gate must require strictly more corroboration than the last, and each transition must produce a written memo so the assumption's history is auditable.

### 1.3 Counter-evidence triggers (invalidation indicators)

Every KAC entry MUST carry a **counter-evidence trigger**: the specific evidence that would falsify it. Examples (illustrative slots, not real cases):

- "Two independent A1-rated sources reporting the absence of pattern X within 30 days."
- "Vendor publishes patch and the campaign tracker shows zero sustainment-cycle activity for 14 days."
- "Sector-peer ISAC reports active hunting found no matching telemetry."

A KAC entry without an invalidation indicator is a creed, not an assumption. The dossier authoring agent MUST refuse to register one.

### 1.4 Graduation

When a KAC entry reaches `SUSTAINED-PATTERN-CONFIRMED`, the dossier emits a **graduation memo** (companion artifact). The memo:

1. States the assumption in past-tense ("we now treat as confirmed that …").
2. Lists every corroborator with Admiralty rating.
3. Cites all dossiers in which the assumption appeared.
4. Recommends downstream posture changes (e.g., new collection requirement, new detection content, new red-team objective).
5. Is reviewed and ratified by the analyst lead before the assumption is treated as confirmed doctrine.

Graduation is a **methodology milestone**, not a threat-level event. THREATCON does not move because a KAC graduates.

---

## 2. Analysis of Competing Hypotheses (ACH)

For every P1 item, the analyst MUST construct an ACH table with **at least 3 competing hypotheses**, score evidence against each, and reach a calibrated conclusion. ACH is the antidote to confirmation bias.

### 2.1 Method

1. **Enumerate hypotheses.** Minimum 3, ideally 4–5. Include at least one null / alternative attribution and one false-flag hypothesis where attribution matters.
2. **Enumerate evidence.** List every piece of available evidence, regardless of which hypothesis it favors.
3. **Score evidence × hypothesis.** Mark each evidence item against each hypothesis:
   - `C` = consistent
   - `I` = inconsistent
   - `N` = neutral (does not discriminate)
4. **Count inconsistencies first.** ACH's core insight: the hypothesis to *reject* is the one with the most `I` marks, not the one to *accept*.
5. **Assess remaining hypotheses.** The surviving hypothesis with the fewest inconsistencies is the candidate. State residual uncertainty using calibrated probability language.

### 2.2 Table format

```
| Evidence (Admiralty) | H1: <hypothesis>     | H2: <hypothesis>     | H3: <hypothesis> |
|----------------------|----------------------|----------------------|------------------|
| E1 (A1)              | C                    | I                    | N                |
| E2 (B2)              | C                    | C                    | I                |
| E3 (C3)              | N                    | I                    | C                |
|----------------------|----------------------|----------------------|------------------|
| Inconsistencies      | 0                    | 2                    | 1                |
| Assessment           | **likely (55–80%)**  | unlikely (20–45%)    | roughly even     |
```

### 2.3 Diagnostic vs corroborative evidence

ACH credits **diagnostic** evidence — evidence consistent with one hypothesis and inconsistent with others. A piece of evidence consistent with all hypotheses is corroborative-class for the cycle but provides no diagnostic value; mark it `N` and note it. This avoids the trap of "five sources agree, so we're confident" when none of those sources can distinguish between the rival explanations.

---

## 3. Indicators & Warnings (I&W) Matrix

The I&W matrix is the dossier's **trip-wire list**: pre-declared indicators whose state determines THREATCON (per `THREATCON-METHODOLOGY.md`) and which feed downstream action items.

### 3.1 Construction

A well-formed I&W indicator has:

- **Name.** Short noun phrase.
- **Threshold.** Quantitative or qualitative bar that must be met for the indicator to **LIT**.
- **Observation window.** Time horizon over which evidence accrues (typical: 12h, 24h, 7d, 14d).
- **Source class.** Where the evidence comes from: open feeds, internal telemetry, ISAC, paid feed.
- **Downstream action.** Which action-item template fires when the indicator LITs.

### 3.2 When does an indicator "LIT"?

An indicator LITs when:

1. The threshold is **observably** met in the window (no inference required), **AND**
2. The corroboration level matches the indicator's source class (e.g., open-feed indicators require ≥1 A-rated or ≥2 B-rated sources; internal-telemetry indicators require system-of-record evidence).

A `PARTIAL` state is recorded when:

- The threshold is approached but not met (e.g., 2 of 3 vectors active for indicator 3), OR
- The evidence is single-source from a B-rated outlet that an A-rated source has not yet confirmed.

A `PARTIAL` contributes 0.5 × the indicator's weight to the composite (per THREATCON formula).

### 3.3 Ordering

I&W indicators are presented in the dossier in this order:

1. Org-named first (highest specificity).
2. Sector-peer materiality second.
3. TTP-class indicators third (helpdesk impersonation, supply-chain corroborator, etc.).
4. Geopolitical / nation-state class fourth.
5. Infrastructure-health (feed offline trajectory, collection-audit pending duration) last.

Ordering matters for human readability — the briefer reads top-down and stops at the first LIT indicator they need to act on.

---

## 4. ICD-203 probability language

Adopted verbatim from IC Directive 203. **Never** mix these terms with `high/medium/low` confidence.

| Term            | Probability band |
|-----------------|------------------|
| Almost certain  | 95–99%           |
| Very likely     | 80–95%           |
| Likely          | 55–80%           |
| Roughly even    | 45–55%           |
| Unlikely        | 20–45%           |
| Very unlikely   | 5–20%            |
| Remote          | < 5%             |

**Usage rules.**

- Every analytic line uses one of these terms.
- Probability term MUST be followed by the percentage band in parentheses, the Admiralty rating, the corroboration count, and the SATs applied. Example: `likely (55–80%; B2 primary, 2-source corroboration, ACH applied)`.
- The terms `possible`, `may`, `could`, `might`, `suggests`, `indicates` are softeners and are forbidden in analytic lines — they convey the *appearance* of judgment without the *commitment* of one.
- The terms `definitely`, `certainly`, `confirmed`, `proven` apply only to **facts** with primary evidence, never to **judgments**.

---

## 5. Admiralty A1–D3 source reliability

Source reliability has two axes: **source** (letter A–F) and **information** (number 1–6). OMNISCIENT collapses to the most-used subgrid: A–D × 1–3.

### 5.1 Source reliability (letter)

| Letter | Meaning                  | Examples                                                                                 |
|--------|--------------------------|------------------------------------------------------------------------------------------|
| A      | Completely reliable      | National CSIRTs (CISA, NCSC-UK), Microsoft Security Response Center, top-tier vendor TIRs |
| B      | Usually reliable         | Established research outlets, mature vendor blogs, recognized independent researchers     |
| C      | Fairly reliable          | Community advisories, sectoral newsletters, recognized but smaller outlets               |
| D      | Not usually reliable     | Single unverified source, anonymous tip, low-context aggregator                          |
| E      | Unreliable               | Known disinformation channel — flag and exclude                                          |
| F      | Reliability unknown      | First-encounter outlet pending vetting                                                   |

### 5.2 Information credibility (number)

| Number | Meaning              | Notes                                                                                 |
|--------|----------------------|---------------------------------------------------------------------------------------|
| 1      | Confirmed            | Independent corroboration from another A-rated source                                 |
| 2      | Probably true        | Consistent with other reporting; no contradicting evidence                           |
| 3      | Possibly true        | Logically consistent, but no corroboration yet                                       |
| 4      | Doubtful             | Not impossible but inconsistent with other reporting — flag                          |
| 5      | Improbable           | Contradicts the bulk of reporting                                                    |
| 6      | Cannot be judged     | Insufficient context to rate                                                         |

### 5.3 Working ratings

Common combinations:

- **A1** — gold standard; one A-rated source confirmed by another A-rated source.
- **A2** — A-rated source, no independent confirmation yet.
- **B2** — B-rated source, no contradictions; typical for vendor write-ups corroborated by community.
- **B3** — B-rated single source, uncorroborated.
- **C3** — community / small-outlet, uncorroborated; flagged for follow-up.
- **D3** — single anonymous or low-context source; usable only with explicit caveat.

### 5.4 Application

- Every source cited in any P1 / P2 / advisory / memo MUST carry an Admiralty rating.
- Composite scoring (see `SCORING-METHODOLOGY.md`) consumes Admiralty as a sub-factor.
- ACH evidence rows annotate each evidence item with its Admiralty rating.
- The dossier's `BLUF` requires Admiralty rating + corroboration count alongside the probability term.

---

## 6. SAT cadence

| SAT                            | When applied                                                       |
|--------------------------------|---------------------------------------------------------------------|
| Key Assumptions Check (KAC)    | Every cycle (register / promote / graduate)                         |
| ACH                            | Every P1 item, every CRITICAL-class assessment                      |
| I&W matrix evaluation          | Every cycle                                                         |
| Devil's advocacy               | Any CRITICAL re-escalation argument, any KAC graduation             |
| Red-team analysis              | At least once per monthly rollup                                   |
| What-if analysis               | When proposing a posture change or budget request                  |
| Premortem                      | Before tabletop trigger, before any new collection acquisition     |

The dossier's Section 26 (ANALYST NOTES) MUST list the SATs applied this cycle.

> SATs are slow. That is their feature, not their bug. They are the difference between an analyst and a feed parser.
