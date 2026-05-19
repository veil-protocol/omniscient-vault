<!--
SPDX-License-Identifier: MIT
File: methodology/CYCLE-WORKFLOW.md
-->

# Cycle Workflow

> **Purpose.** Define the end-to-end operational rhythm: how a cycle is opened, executed, dispositioned, and archived; how special-case cycles (weekend catch-up, extended 7-day catch-up, CRITICAL, monthly rollup) differ from the standard 12-hour cycle; and how durable cross-cycle trackers (carry-over master, CRITICAL log, ops-disruption watch, hunt KQL package) are maintained.

This is the operator's playbook. The AI-CLI-agnostic runbook (`docs/AI-CLI-AGNOSTIC-RUNBOOK.md`) covers the agent prompts that drive each step.

---

## 1. Standard daily cycle

A standard cycle is a **12-hour window** (`AM` for 04:00–10:00 local cycle author start, `PM` for 16:00–22:00). The operator's wall-clock commitment is **15–30 minutes**; the agent does the rest.

```mermaid
flowchart LR
    A[Pull delta from scoring API] --> B[Triage P1 / P2 / P3]
    B --> C[Author BLUF dossier]
    C --> D[Spawn vault-population agents]
    D --> E[Review + publish]
    E --> F[Update carry-over master tracker]
```

### Step 1 — Pull delta

```bash
curl -s "http://localhost:8000/cycle/delta?window=12h" -o cycles/$(date +%F)-$cycle/delta.json
```

The delta JSON contains every scored item in the window with: title, link, pubDate, source, Admiralty, PIR mapping, base / multiplied / INFRA-adjusted scores, entity extractions, and provisional priority band.

### Step 2 — Triage

The agent ingests the delta and emits a triage manifest: confirmed P1 set, P2 set, P3 sample, and items flagged for human review (borderline scores, attribution-ambiguous, novel-actor candidates).

### Step 3 — Author the dossier

The dossier-authoring agent (see runbook) produces the 28-section BLUF following `BLUF-DOSSIER-SPEC.md`. The agent runs the **skeleton-first protocol**: write all 28 section headers + frontmatter in one pass, then fill section by section. This protects against partial-write failures on long documents.

### Step 4 — Spawn vault-population agents

Once the dossier exists, parallel agents (or sequential, if the CLI doesn't support parallel) fan out to:

- Create per-P1 advisory pages.
- Update or open campaign cards.
- Update or open KAC entries.
- Update or open watch entries (`W-NN`).
- Update or open action items.
- Update or open adversary profile pages.
- Append to the monthly KQL hunt package.

### Step 5 — Operator review

The operator reads BLUF, scans P1-condensed (Section 11), reviews the assumption register, and either:

- Accepts and publishes (sets `validation_status: published` in frontmatter).
- Returns to the agent with edit requests (specific section + change spec).

### Step 6 — Carry-over master tracker

After publication, the carry-over master tracker (`trackers/carry-over-master.md`) is updated with: any new carry-over items, status updates on existing ones, and closure of items resolved in this cycle.

### Time budget (standard cycle)

| Step                    | Operator time | Agent time          |
|-------------------------|---------------|---------------------|
| Pull delta              | 1 min         | n/a                 |
| Triage                  | 0 min         | 30–90s              |
| Dossier authoring       | 0 min         | 5–15 min            |
| Vault population        | 0 min         | 3–8 min (parallel)  |
| Review & publish        | 10–20 min     | n/a                 |
| Carry-over update       | 2 min         | n/a                 |
| **Total**               | **~15–25 min**| ~10–25 min wall     |

---

## 2. Weekend catch-up cycle (3-day backfill)

When operator absence creates a 48–96h gap, the next cycle is a **weekend catch-up** with a 3-day window.

### Differences vs standard

- `cycle_type: WEEKEND-CATCHUP`
- Window: `window_start` is the close of the last published cycle; `window_end` is current time. `window_hours` may be 60–96.
- Delta endpoint: `/cycle/snapshot/backfill?start=<ISO>&end=<ISO>` (snapshot-style; the standard `/cycle/delta` is gap-aware but the backfill route handles the API 5,000-item cap pagination correctly).
- Dossier word-count target: 8,000–10,000.
- KAC: assumptions registered 48h ago that received no new corroboration in the gap are explicitly marked `gap-untested` in the assumption register.
- Cross-cycle pattern section is mandatory (vs optional in standard cycle).

### Operator time

~30–45 minutes operator time, longer review pass because volume is higher.

---

## 3. Extended catch-up cycle (7-day window)

When the gap is 5–9 days (common around holidays, leave, or competing-demand pressure), execute an **extended catch-up 7-day** cycle.

### Differences

- `cycle_type: EXTENDED-CATCHUP-7DAY`
- `window_days: 7.0`
- **API 5,000-item cap caveat is unavoidable.** The dossier MUST:
  - Document the cap as a Feed Health line item.
  - Run a per-day backfill enumeration to estimate true volume (`backfill_total` vs `delta_returned`).
  - Apply the `>15% under-sample → 0.07 INFRA penalty` (per `THREATCON-METHODOLOGY.md`).
  - Compute confidence-band penalty on the INFRA-adjusted composite.
- Dossier word-count target: 10,000–13,000.
- A dedicated mid-window Geopolitical section is mandatory (Section 3 of the spec, normally optional outside nation-state cycles).
- Tier-set escalation review is required: any watch entry that has sustained for the full 7-day window at HIGH or CRITICAL escalates per the watch state machine.

### Operator time

~45–75 minutes. Most of the time is review, not authoring.

### Backfill mechanics

```bash
# Per-day enumeration for true-volume estimate
for d in $(seq 0 6); do
  start=$(date -u -v -${d}d +%Y-%m-%dT00:00:00Z)
  end=$(date -u -v -${d}d +%Y-%m-%dT23:59:59Z)
  curl -s "http://localhost:8000/cycle/snapshot/backfill?start=$start&end=$end&count_only=true" \
    | jq '.true_count'
done | awk '{s+=$1} END {print "true_total:", s}'
```

Compare `true_total` to the count of items returned by a single full-window `/cycle/delta`. The delta will cap at 5,000; the difference is the under-sample.

---

## 4. CRITICAL cycle

A CRITICAL cycle is invoked when:

- `THREATCON_composite ≥ 0.75`, OR
- A single P1 item has `nominal_score ≥ 1.35`, OR
- An org-direct trigger fires (org-named in P1, peer 8-K materiality disclosure).

### Differences

- `cycle_type: CRITICAL`
- Dossier word-count target: 8,000–10,000 (tighter focus than weekend catch-up).
- Cycle cadence collapses: next cycle is at most **4 hours** away (or sooner if event evolves), not the standard 12 hours.
- Mandatory companion artifacts: tabletop trigger memo, CISO-pathway escalation note, executive briefing draft.
- The dossier's verbal-briefing script (Section 28) is **executive-leadership format** (not standup-format).
- Devil's advocacy is mandatory on the trigger event.
- A permanent entry in `trackers/CRITICAL-THREATCON-LOG.md` is appended (see §6 below).

### Standdown

A CRITICAL cycle does not auto-stand-down. The first cycle to return below `THREATCON ≥ 0.75` writes a "CRITICAL standdown" memo summarizing what changed and what the standing posture is going forward.

---

## 5. Monthly rollup

The first business day of each month produces a **monthly rollup** cycle.

### Inputs

- Every standard / catch-up / CRITICAL dossier of the prior month.
- The carry-over master tracker delta.
- The KAC registry delta (registrations, promotions, graduations, expirations).
- The watch ledger delta.
- The action-item tracker completion-rate analytics.

### Outputs

- `monthly/YYYY-MM-rollup.md` — a 9,000–12,000 word strategic memo summarizing:
  - Tempo (P1 volume by day, trend lines).
  - KAC inventory (active, promoted, graduated, expired).
  - Watch ledger inventory (opened, closed, tier-set conversions).
  - Action-item completion rate, MTTR, aged items.
  - Cross-cycle patterns (named).
  - Calibration retro (probability terms used, accuracy if measurable).
  - Collection-acquisition recommendations.

- `monthly/YYYY-MM-rollup-tear-line.md` — a 1-page executive tear line.

### Operator time

~2 hours, mostly review and calibration narrative. The agent produces the structural draft.

---

## 6. Permanent trackers

### 6.1 Carry-over master tracker (`trackers/carry-over-master.md`)

A single, append-only document listing every item carried across cycles. Each row:

| Field            | Notes                                                              |
|------------------|--------------------------------------------------------------------|
| Carry-over ID    | Monotonic; never reused                                            |
| Opened           | ISO timestamp + originating cycle                                  |
| Category         | `intel-item | action | watch | KAC | collection-req | infra`        |
| Title            | Short noun phrase                                                  |
| Status           | `Open | In progress | Blocked | Resolved`                          |
| Last touched     | ISO timestamp + cycle reference                                    |
| Closure rationale| Required when status → `Resolved`                                  |
| Linked artifacts | Dossier cycle IDs, advisory paths, KAC IDs, watch IDs              |

The master tracker is read by every cycle's pre-flight to determine what carries in.

### 6.2 CRITICAL THREATCON log (`trackers/CRITICAL-THREATCON-LOG.md`)

Permanent append-only log of every CRITICAL cycle:

| Field           | Notes                                                       |
|-----------------|-------------------------------------------------------------|
| Cycle ID        | The triggering dossier's ID                                 |
| Trigger event   | Short noun phrase + triggering item link                    |
| Composite       | Numeric                                                     |
| Streak length   | Cycles at CRITICAL                                          |
| Standdown cycle | ID of the first cycle to drop below 0.75 (filled later)     |
| Posture shift   | Any durable doctrine change emitted by the event            |

This log is reviewed quarterly to detect threshold-calibration drift.

### 6.3 Operations Disruption Watch (`trackers/ops-disruption-watch.md`)

Items that disrupted operator workflow (tooling outage, collection-stack failure, agent crash). Convention:

```
- 2026-MM-DD [HH:MMz] | <component> | <impact 1 line> | <resolution status> | <follow-up ID>
```

The watch is reviewed monthly and a `disruption-rollup` is appended to the monthly rollup tear line.

### 6.4 Hunt KQL package (`hunts/YYYY-MM-hunt-package.md`)

A monthly accumulator of every ready-to-run hunt query emitted by any P1's Hunt Package subsection (per `BLUF-DOSSIER-SPEC.md` Section 10).

Each hunt entry:

```yaml
- hunt_id: HUNT-YYYY-MM-NN
  hypothesis: "We assess that <hypothesis>."
  technique: T1XXX
  query_language: KQL                  # KQL | SPL | Sigma
  log_sources: [SignInLogs, AuditLogs]
  query: |
    <ready-to-run query>
  expected_observables: [...]
  fp_guidance: |
    <FP guidance>
  escalation: |
    <escalation criteria>
  source_cycle: 2026-MM-DD-AM
  source_p1_id: P1-NN
```

The hunt package is reviewed by detection engineering; new content there cross-references back into the dossier.

---

## 7. Cycle decision tree

```mermaid
flowchart TD
    Q1{Gap since last published cycle?}
    Q1 -->|≤ 24h| C1[STANDARD]
    Q1 -->|24–96h| C2[WEEKEND-CATCHUP]
    Q1 -->|5–9 days| C3[EXTENDED-CATCHUP-7DAY]
    Q1 -->|> 9 days| Q2{Reason for gap?}
    Q2 -->|operator absence| C3
    Q2 -->|systemic outage| C4[CRITICAL — outage-class]

    C1 --> Q3{Composite ≥ 0.75 OR P1 score ≥ 1.35 OR org-direct trigger?}
    Q3 -->|yes| C5[CRITICAL]
    Q3 -->|no| C6[publish STANDARD]

    C2 --> Q3
    C3 --> Q3
```

---

## 8. Common pitfalls

- **Skeleton-first or it crashes.** Long dossiers (>10k words) fail mid-write on some CLIs. The agent prompts in the runbook enforce skeleton-first; do not bypass.
- **Don't write through the API cap.** If `/cycle/delta` returns exactly 5,000 items, you are at the cap. Always backfill.
- **CRITICAL cycles end with standdown memos, not silence.** A CRITICAL with no standdown record creates a perpetual posture lie.
- **Carry-over rot.** Items left `Open` for 30+ cycles without touch should be force-reviewed: close, archive, or escalate. The monthly rollup checks for this.
- **Hunt package without operator FP guidance.** Any KQL emitted without FP guidance MUST be flagged for detection-engineering review before publishing.

> The cycle is a heartbeat. Standard cycles produce rhythm; catch-up cycles correct drift; CRITICAL cycles handle exceptions; monthly rollups remember. Skip any one and the program drifts.
