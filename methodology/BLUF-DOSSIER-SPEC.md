<!--
SPDX-License-Identifier: MIT
Project: omniscient-vault — open-source CTI methodology stack
File: methodology/BLUF-DOSSIER-SPEC.md
-->

# BLUF Dossier Specification (OMNISCIENT 28-Section Format)

> **Purpose.** Define the production-grade Bottom Line Up Front (BLUF) intelligence dossier emitted at each collection cycle. The format is opinionated, IC-standards-aligned (ICD-203, Admiralty source rating), and designed to be parseable by Obsidian Dataview, downstream automation, and human leadership consumers in the same pass.

This spec is the canonical contract between the **collection layer** (RSS / scoring API), the **AI authoring agent**, and the **vault store** (markdown + frontmatter).

---

## 1. Document anatomy at a glance

```mermaid
flowchart TD
    A[Frontmatter v1.1] --> B[1. HEADER]
    B --> C[2. THREATCON]
    C --> D[3. GEOPOLITICAL]
    D --> E[4. PIR COVERAGE]
    E --> F[5. FEED HEALTH]
    F --> G[6. BLUF — 3 paragraphs]
    G --> H[7. ASSUMPTIONS REGISTER]
    H --> I[8. I&W MATRIX]
    I --> J[9. METRICS]
    J --> K[10. P1 FULL]
    K --> L[11. P1 CONDENSED]
    L --> M[12. P2]
    M --> N[13. CAMPAIGN TRACKER]
    N --> O[14. ADVERSARY PROFILES]
    O --> P[15. THREAT LANDSCAPE]
    P --> Q[16. ATT&CK COVERAGE]
    Q --> R[17. RISK MATRIX]
    R --> S[18. DETECTION COVERAGE]
    S --> T[19. RED TEAM QUEUE]
    T --> U[20. P3 SAMPLE]
    U --> V[21. WATCHLIST]
    V --> W[22. ACTION ITEMS]
    W --> X[23. COLLECTION REQS]
    X --> Y[24. CROSS-CYCLE PATTERNS]
    Y --> Z[25. META-INTEL]
    Z --> AA[26. ANALYST NOTES]
    AA --> AB[27. IOC APPENDIX]
    AB --> AC[28. TEAR LINE + VERBAL BRIEFING + FOOTER]
```

A dossier MUST contain all 28 numbered sections. Sections with no content for the cycle render the literal string `insufficient collection this cycle` — never omit the header, and never fabricate content.

---

## 2. Frontmatter requirements

Every dossier opens with YAML frontmatter (template version `1.1`). The frontmatter is the contract Dataview queries depend on; field names and types are stable.

```yaml
---
title: "OMNISCIENT CTI DOSSIER — YYYY-MM-DD CYCLE"
date: YYYY-MM-DD
cycle: YYYY-MM-DD-CYCLE              # e.g. 2026-05-18-AM
cycle_type: STANDARD                  # STANDARD | WEEKEND-CATCHUP | EXTENDED-CATCHUP-7DAY | CRITICAL | MONTHLY-ROLLUP
window_start: YYYY-MM-DDTHH:MM:SSZ    # ISO-8601 UTC
window_end:   YYYY-MM-DDTHH:MM:SSZ
window_hours: 12                      # numeric; use window_days for >24h cycles
threatcon: HIGH                       # LOW | MEDIUM | HIGH | CRITICAL
threatcon_composite: 0.62             # 0.00–1.00
threatcon_infra_adjusted: 0.55        # composite minus collection-degradation penalty
streak_consecutive_high_or_critical: 7
classification: TLP:GREEN             # follows FIRST.org TLP 2.0
distribution: "Internal — CTI / Detection / Leadership"
template_version: "1.1"
quality: A                            # A | B | C — analyst self-assessment
validation_status: in_progress        # in_progress | reviewed | published
tags: [BLUF, OMNISCIENT, cti, YYYY-MM]
companion_artifacts:
  - path/to/advisory-or-memo.md
  - path/to/campaign-card.md
---
```

**Validation rules.**

- `cycle` MUST be unique across the vault (used as Dataview primary key).
- `threatcon` MUST agree with the threshold band of `threatcon_composite` (see `THREATCON-METHODOLOGY.md`).
- `companion_artifacts` lists every memo / advisory / tracker the dossier promotes or depends on (vault-population agents read this).

---

## 3. The 28 sections

For each section: **Purpose** (what it answers) → **Required fields** (what must be present) → **Format conventions** → **Placeholder** (illustrative template only, never an excerpt from a real cycle).

### Section 1 — HEADER

- **Purpose.** Provenance and cadence justification.
- **Required.** Cycle, Type, Classification, Window, Days covered, Cadence justification (one sentence), Author, Review state, Companion artifacts list.
- **Format.** Single block of bolded label-colon-value lines, no table.
- **Placeholder.**
  ```
  **Cycle**: YYYY-MM-DD-AM | **Type**: STANDARD | **Classification**: TLP:GREEN
  **Window**: ISO-START → ISO-END (12h)
  **Cadence justification**: Standard 12-hour AM cycle; prior PM closed at HH:MMz.
  **Author**: <ROLE> / <NICHE>  **Reviewer**: <ROLE>
  **Companion artifacts**: <links>
  ```

### Section 2 — THREATCON

- **Purpose.** Single number every reader can act on.
- **Required.** Composite, INFRA-adjusted composite, band, streak count, signed driver list, re-escalation argument (if HIGH→CRITICAL or CRITICAL hold).
- **Format.** Table of drivers with `(+)` or `(-)` signs and decimal weight contributions; final line states **Decision**.
- **Placeholder.** See `THREATCON-METHODOLOGY.md` for the composite formula and band thresholds.

### Section 3 — GEOPOLITICAL

- **Purpose.** Why is this nation-state behavior occurring now? Required only when a P1 or P2 item is nation-state attributed.
- **Required.** One paragraph per actor with: attribution, driver, duration forecast, sector implication.
- **Format.** Bolded country-actor headers; max 4 paragraphs.

### Section 4 — PIR COVERAGE

- **Purpose.** Did we collect against every priority requirement?
- **Required.** Table of all 7 PIRs (extendable per `PIR-METHODOLOGY.md`) with: definition, cycle item count, trend arrow vs prior cycle, status (`strong | adequate | chronic-low | blind`).
- **Format.** Markdown table; bold any PIR flagged `chronic-low` or `blind`.

### Section 5 — FEED HEALTH

- **Purpose.** Trust calibration for everything downstream.
- **Required.** Feeds nominal, feeds offline ≥24h, feeds degraded, API cap behaviour, open INFRA tickets, confidence-band penalty applied, lineage doc reference.
- **Format.** Bulleted list; declare `INFRA Day N — CHRONIC` if >21 days unresolved.

### Section 6 — BLUF

- **Purpose.** Three-paragraph executive answer.
- **Required.** Window summary line; 1–3 numbered strategic developments; THREATCON disposition; INFRA disposition; posture verdict.
- **Format.** Every analytic claim uses calibrated probability language (`almost certain`, `very likely`, …) and cites Admiralty rating + corroboration count. Always written in first-person plural (`we assess`).
- **Placeholder.** `We assess it is <probability term> (<percentage band>; <Admiralty rating>, <N>-source corroboration) that <assessment>. Directly answers PIR-<n>.`

### Section 7 — ASSUMPTIONS REGISTER

- **Purpose.** Make every load-bearing assumption falsifiable.
- **Required.** Table with: ID (`A-YYYY-MM-DD-NN`), assumption text, confidence rating, counter-evidence trigger, status.
- **Format.** Status vocabulary: `tested next cycle | will test | recurring | doctrine review`.

### Section 8 — I&W MATRIX

- **Purpose.** Trip-wire indicators with explicit thresholds.
- **Required.** Indicator description, threshold, cycle observation, trigger (`YES` / `NO` / `partial`), downstream action item ID if triggered.
- **Format.** Indicators ordered: org-named first, sector-peer second, TTP-class third, geopolitical fourth, infra-health last.

### Section 9 — METRICS

- **Purpose.** Numbers Dataview can aggregate.
- **Required.** Volume table (items, P1, P2 by day or by cycle), KAC delta table, watch ledger movement.
- **Format.** Markdown tables only; totals row mandatory.

### Section 10 — P1 ITEMS (FULL TREATMENT)

- **Purpose.** Decision-grade write-up for highest-priority items.
- **Required per item.** Header tags (Priority, campaign link, new/carried, confidence) → PIR mapping → Source reliability per cite → Diamond Model (4 vertices) → Kill-chain phase → ACH (≥3 hypotheses) → Risk quantification (likelihood × impact, dollar band, residual risk, controls under stress) → Detection coverage row → IOC shelf-life note → Hunt package (hypothesis, expected observables, ready-to-run KQL/SPL/Sigma, log sources, FP guidance, escalation) → Adversary emulation plan with go/no-go → Action required.
- **Format.** Each P1 is a level-3 heading `### P1-NN — <SHORT TITLE>`. Subsections are level-4.

### Section 11 — P1 ITEMS (CONDENSED INDEX)

- **Purpose.** Single-screen table the briefer scans before standup.
- **Required.** ID, title (≤60 chars), score, PIR, campaign link, action ID.

### Section 12 — P2 ITEMS

- **Purpose.** Sector-context items that don't yet meet P1.
- **Required.** Header tags, PIR, sources with Admiralty, TTPs, kill-chain phase, business impact band, delta from last cycle, red-team applicability flag.
- **Format.** Compact: 4–6 lines per item.

### Section 13 — CAMPAIGN TRACKER

- **Purpose.** Persistent multi-cycle adversary activity.
- **Required.** Codename, first observed, status (`Active | Dormant | Closed`), adversary, cycle count, item table (ID, description, priority, kill-chain phase), linkage basis paragraph.

### Section 14 — ADVERSARY PROFILES

- **Purpose.** Capability / Intent / Opportunity for each actor in scope.
- **Required.** Attribution, sponsorship, tier, objective, C/I/O assessment, TTP evolution timeline, predictive line with indicator to watch, duration forecast.

### Section 15 — THREAT LANDSCAPE

- **Purpose.** Tempo and trend across vectors.
- **Required.** Table: vector, tempo, trend arrow, 7d avg, 30d avg, PIR alignment; flag any vector >2σ above 30d avg as `statistical anomaly / breakout`.

### Section 16 — ATT&CK COVERAGE

- **Purpose.** Tactic-level visibility into collection blind spots.
- **Required.** 14-tactic heatmap with feed-count per tactic; tactics at 0 coverage explained (e.g. `pre-attack = dark-web feed needed`).

### Section 17 — RISK MATRIX

- **Purpose.** Place every tracked threat on a 4×4 likelihood × impact grid.
- **Required.** Dollar exposure band on every P1/P2; flag items that exceed declared organizational risk appetite.

### Section 18 — DETECTION COVERAGE MATRIX

- **Purpose.** Show every active threat's detection posture in one place.
- **Required.** Columns: IDS, SIEM, EDR, IOC, last-validated date. Summary line: `X of Y with no SIEM rule; X of Y never validated`. Flag IOC-only detection as a single point of failure with shelf-life reference.

### Section 19 — RED TEAM QUEUE

- **Purpose.** Translate intel into adversary-emulation candidates.
- **Required.** Per candidate: urgency, relevance class (direct / sector / general), detection gap class, LOE estimate, campaign link. Note compound-engagement opportunities.

### Section 20 — P3 SAMPLE

- **Purpose.** Show the long tail; never enumerate all of it.
- **Required.** Up to 10 representative items: title, source, category, corroboration count, one-line relevance, campaign link if any.

### Section 21 — WATCHLIST

- **Purpose.** Items the analyst is holding open across cycles (use `W-NN` IDs).
- **Required.** ID, item, last update, status (`Active | Monitoring | Resolved`), cycle count, delta. Watches >7 days at HIGH/CRITICAL escalate per `THREATCON-METHODOLOGY.md`.

### Section 22 — ACTION ITEMS

- **Purpose.** Every commitment leaving the dossier is tracked here.
- **Required.** ID, action text, phase (`Discovered | Triaged | In progress | Complete`), owner role (not name), due date, campaign link, notes.

### Section 23 — COLLECTION REQUIREMENTS MATRIX

- **Purpose.** Tie unmet PIR coverage to acquisition decisions.
- **Required.** PIR, requirement, source count, status, gap or acquisition plan with cost estimate band.

### Section 24 — CROSS-CYCLE PATTERNS

- **Purpose.** What the last N cycles, taken together, tell us.
- **Required.** Named pattern, evidence basis, KAC entry it supports or challenges, statistical anomaly note from trend data.

### Section 25 — META-INTELLIGENCE

- **Purpose.** Self-audit.
- **Required.** Prior-cycle accuracy if measurable, false-positive rate, cycle time, bias check (flag any single campaign that consumed >40% of analytic attention), prior-cycle corrections, retroactive scoring notes.

### Section 26 — ANALYST NOTES

- **Purpose.** Free-form operator commentary.
- **Required.** SATs applied this cycle, operational commentary, red-team recommendations, collection-acquisition arguments, RFI responses, strategic questions for next cycle.

### Section 27 — IOC APPENDIX

- **Purpose.** Machine-extractable indicator table.
- **Required.** Type, defanged value, campaign link, Admiralty rating, SIEM export status, shelf-life estimate.
- **Format.** All IOCs defanged (`example[.]com`, `hxxps://`). Public-source IOCs flagged with burn-timeline note.

### Section 28 — TEAR LINE + VERBAL BRIEFING + FOOTER

- **Tear Line.** Executive paragraph in leadership language: threat posture, dollar exposure band, regulatory implications, risk-appetite alignment, investment decision points.
- **Verbal Briefing Script.** 5-minute structured script with timing marks (`0:00–0:30 opening`, `0:30–2:00 P1 #1`, `2:00–3:30 P1 #2`, `3:30–4:15 risk context`, `4:15–5:00 forward look`) plus 3 anticipated Q&A.
- **Footer.** Distribution, next dossier DTG, RFI channel, deconfliction codes, `// END DOSSIER //` sentinel.

---

## 4. Word-count targets by cycle type

| `cycle_type`             | Target word count | Notes                                                     |
|--------------------------|-------------------|-----------------------------------------------------------|
| `STANDARD`               | 7,000 – 9,000     | 12-hour AM or PM cycle, 1–2 P1, normal feed health        |
| `WEEKEND-CATCHUP`        | 8,000 – 10,000    | 3-day backfill via `/cycle/snapshot/backfill`             |
| `EXTENDED-CATCHUP-7DAY`  | 10,000 – 13,000   | 7-day window; expect API 5,000-item cap; backfill required |
| `CRITICAL`               | 8,000 – 10,000    | Tighter focus on escalating event; deep ACH on the trigger |
| `MONTHLY-ROLLUP`         | 9,000 – 12,000    | Tempo + trends + KAC graduation summary                   |

Authoring agents that exceed +20% of the upper bound MUST split a P1-FULL into a separate companion advisory and link it from `companion_artifacts`.

---

## 5. Critical authoring rules

1. **Never fabricate.** If feeds don't contain enough data for a section, write `insufficient collection this cycle` — do not invent threats.
2. **Never state confidence without basis.** "High confidence" alone is forbidden. Always: `<probability term> (<Admiralty rating>, <N>-source corroboration, <SATs applied>)`.
3. **Always separate fact from judgment.** Facts use past-tense reporting. Judgments use `we assess` / `we judge`.
4. **Always defang IOCs.**
5. **Always include invalidation indicators on assumptions.**
6. **Always estimate IOC shelf-life.** Published IOCs from government advisories assume <48h for nation-state actors.
7. **Always map to PIRs.** Items not answering any PIR are deprioritized to P3 with an explicit note.
8. **Always flag detection gaps.** A P1 with no SIEM rule is a critical finding by itself.
9. **Always provide hunt packages on P1 items with ready-to-run queries.**
10. **Always include the verbal briefing script.**
11. **Never use `high/medium/low` for confidence** — use the calibrated probability terms from `KAC-ACH-IW-METHODOLOGY.md`.
12. **Never assess a P1 without ACH.** Minimum 3 competing hypotheses evaluated.

---

## 6. Downstream contracts

- The frontmatter is consumed by Dataview queries in vault cockpits (see `FRONTMATTER-SCHEMA.md`).
- `companion_artifacts` is consumed by the vault-population agent to propagate advisories, memos, and tracker updates (see `docs/AI-CLI-AGNOSTIC-RUNBOOK.md`).
- The IOC appendix is consumed by export scripts that push to SIEM/TIP integrations.
- The action-item tracker is consumed by the monthly rollup agent for completion-rate analytics.

> The dossier is a **product**, not a report. It must be terminal-grep-able, Dataview-aggregable, and human-briefable in the same document — that is the entire design contract.
