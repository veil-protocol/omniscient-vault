<!--
SPDX-License-Identifier: MIT
File: methodology/FRONTMATTER-SCHEMA.md
-->

# Frontmatter Schema (v1.1)

> **Purpose.** Define the YAML frontmatter contract for the eight artifact types in the OMNISCIENT vault. The frontmatter is the **machine-readable spine**: Dataview queries, vault-population agents, and downstream automation all depend on stable field names, types, and enums. Body content is human-facing; frontmatter is machine-facing.

The schema version is `1.1`. Adopters MUST set `template_version: "1.1"` (string, quoted) on every artifact.

---

## 1. Artifact types

| Type                  | Path convention                                | Purpose                                              |
|-----------------------|------------------------------------------------|------------------------------------------------------|
| `dossier`             | `cycles/YYYY-MM-DD-CYCLE.md`                   | The 28-section BLUF                                  |
| `advisory-ingestion`  | `advisories/YYYY-MM-DD-<short-slug>.md`        | Per-P1 ingestion record + posture                    |
| `briefing`            | `briefings/YYYY-MM-DD-<audience>.md`           | Audience-tailored brief drafts                       |
| `strategic-memo`      | `memos/YYYY-MM-DD-<topic>.md`                  | KAC graduation, doctrine-change, posture memo        |
| `campaign`            | `library/campaigns/<codename>.md`              | Persistent multi-cycle campaign card                 |
| `surface`             | `library/surfaces/<surface>.md`                | Attack-surface deep-dive                             |
| `recipe`              | `library/recipes/<technique>.md`               | Reusable detection / hunt / response recipe         |
| `scenario`            | `library/scenarios/<scenario>.md`              | Tabletop / adversary-emulation scenario              |

Path conventions are recommendations; the `type` field in frontmatter is authoritative.

---

## 2. Common fields (all types)

```yaml
title: string                        # human-readable title
type: enum                           # one of the 8 types above
date: YYYY-MM-DD                     # date of artifact creation
template_version: "1.1"
classification: enum                 # TLP:CLEAR | TLP:GREEN | TLP:AMBER | TLP:AMBER+STRICT | TLP:RED
distribution: string                 # free-text audience descriptor
tags: list[string]                   # cross-cutting tags; always include type-tag
created_by: string                   # role/identifier of author; never personal name
status: enum                         # draft | in_progress | reviewed | published | archived
related: list[string]                # paths or vault links to related artifacts
```

### Validation rules (universal)

- `type` MUST be one of the 8 enums; unknown types are a hard error.
- `classification` MUST be set; default to `TLP:GREEN` when unspecified.
- `status` transitions are monotonic forward: `draft → in_progress → reviewed → published → archived`. Backward transitions require an explicit `status_change_reason`.
- `tags` MUST contain at least the artifact's own type as a tag (e.g., `dossier`).

---

## 3. Type: `dossier`

The full dossier frontmatter is specified in `BLUF-DOSSIER-SPEC.md` §2. Recap of dossier-specific fields:

```yaml
type: dossier
cycle: YYYY-MM-DD-CYCLE              # unique key
cycle_type: enum                     # STANDARD | WEEKEND-CATCHUP | EXTENDED-CATCHUP-7DAY | CRITICAL | MONTHLY-ROLLUP
window_start: ISO-8601-UTC
window_end:   ISO-8601-UTC
window_hours: number                 # use window_days for >24h cycles
window_days: number                  # optional, alternative to window_hours
threatcon: enum                      # LOW | MEDIUM | HIGH | CRITICAL
threatcon_composite: float           # 0.00–1.00
threatcon_infra_adjusted: float
streak_consecutive_high_or_critical: integer
companion_artifacts: list[string]
quality: enum                        # A | B | C — analyst self-assessment
validation_status: enum              # in_progress | reviewed | published
```

### Dossier validation

- `cycle` is unique across the vault; collisions are a hard error.
- `threatcon` band must agree with `threatcon_composite` per `THREATCON-METHODOLOGY.md`.
- `cycle_type` determines word-count target (see `BLUF-DOSSIER-SPEC.md` §4); agents that exceed by >20% must emit a companion advisory.

---

## 4. Type: `advisory-ingestion`

Per-P1 detailed write-up; the dossier's Section 10 (P1 FULL) summarizes, the advisory carries the durable record.

```yaml
type: advisory-ingestion
source_cycle: YYYY-MM-DD-CYCLE
source_p1_id: P1-NN
priority: enum                       # P1 | P2 (advisories are rare for P2; usually P1)
pirs: list[enum]                     # [PIR-1, PIR-3]
threat_actor: list[string]           # named actors; empty if none
malware_families: list[string]
campaigns: list[string]              # linked campaign codenames
cve_ids: list[string]                # zero or more
mitre_techniques: list[string]       # T-prefixed
admiralty: enum                      # A1 | A2 | B2 | B3 | C3 | D3
corroboration_count: integer
active_exploitation: boolean
nominal_score: float
infra_adjusted_score: float
detection_status: enum               # detected | partial | undetected | unknown
detection_gap: list[enum]            # IDS | SIEM | EDR | IOC | NDR
ioc_shelf_life_hours: integer
red_team_applicable: boolean
emulation_loe: enum                  # XS | S | M | L | XL
action_item_ids: list[string]        # AI-NN style IDs the advisory creates or updates
hunt_id: string                      # HUNT-YYYY-MM-NN if applicable
```

### Required body sections (advisory)

1. Summary
2. Diamond Model
3. Kill-chain phase
4. ACH (≥3 hypotheses)
5. Risk quantification (likelihood × impact, dollar band, residual risk, controls)
6. Detection coverage row
7. IOC table (defanged)
8. Hunt package
9. Adversary emulation plan with go/no-go
10. Action items

---

## 5. Type: `briefing`

Audience-tailored brief; same intel, different language for a different reader.

```yaml
type: briefing
audience: enum                       # operator | analyst-team | lead | leadership | exec | external-peer
source_cycle: YYYY-MM-DD-CYCLE
duration_minutes: integer            # target spoken duration
format: enum                         # written | spoken | hybrid
key_judgments: list[string]          # ≤3 single-sentence judgments
asks: list[string]                   # decisions sought from the audience
distribution: string                 # audience-specific channel
```

Briefings inherit classification from the source cycle unless explicitly raised; never silently lower.

---

## 6. Type: `strategic-memo`

For KAC graduations, doctrine changes, posture pivots, collection-acquisition justifications.

```yaml
type: strategic-memo
memo_kind: enum                      # kac-graduation | doctrine-change | posture-shift | acquisition-request | calibration-retro | standdown
source_cycle: YYYY-MM-DD-CYCLE       # if cycle-triggered
related_kac_id: string               # KA-NN, if memo_kind == kac-graduation
related_watch_ids: list[string]      # W-NN, if applicable
recommendation: string               # one-sentence recommendation
decision_owner_role: string          # role title; never personal name
decision_due: YYYY-MM-DD
decision_outcome: enum               # pending | ratified | modified | rejected
```

`memo_kind: kac-graduation` MUST set `related_kac_id`. `memo_kind: standdown` MUST be paired with a CRITICAL cycle in `source_cycle`.

---

## 7. Type: `campaign`

Persistent campaign card; spans many cycles.

```yaml
type: campaign
codename: string                     # uppercase short codename
first_observed: YYYY-MM-DD
last_touched: YYYY-MM-DD
status: enum                         # active | dormant | closed
adversary: list[string]
adversary_tier: enum                 # criminal | hacktivist | ransomware-ecosystem | apt | nation-state
sector_targets: list[string]
geo_targets: list[string]
mitre_techniques: list[string]
cycle_count: integer                 # number of cycles in which the campaign appeared
linked_advisories: list[string]      # advisory file paths
linkage_basis: string                # one paragraph explaining the cluster justification
```

### Validation

- `codename` is globally unique; collisions are a hard error.
- `linkage_basis` is mandatory — a campaign cluster without an explicit linkage justification is a doctrine violation.

---

## 8. Type: `surface`

Attack-surface deep-dive (e.g., "helpdesk-impersonation", "OAuth-app-consent", "edge-VPN-perimeter").

```yaml
type: surface
surface_name: string
sector_relevance: enum               # primary | adjacency | general
common_actors: list[string]
common_ttps: list[string]
common_cves: list[string]
detection_recipes: list[string]      # paths to recipe artifacts
related_advisories: list[string]
related_campaigns: list[string]
maturity: enum                       # nascent | developing | mature | retired
```

---

## 9. Type: `recipe`

A reusable detection, hunt, or response recipe. The hunt-package monthly accumulator pulls from these.

```yaml
type: recipe
recipe_kind: enum                    # detection | hunt | response | enrichment | reporting
technique: list[string]              # T-prefixed
log_sources: list[string]
query_language: enum                 # KQL | SPL | Sigma | YARA | Suricata | osquery | bash
ready_to_run: boolean
false_positive_class: enum           # low | moderate | high
maturity: enum                       # draft | tested | production | deprecated
related_surfaces: list[string]
related_advisories: list[string]
```

### Body content (recipe)

- Hypothesis (one sentence)
- Expected observables
- Ready-to-run query
- False-positive guidance
- Escalation criteria

---

## 10. Type: `scenario`

A tabletop or adversary-emulation scenario.

```yaml
type: scenario
scenario_kind: enum                  # tabletop | emulation | purple-team | full-spectrum
adversary: list[string]
sector_alignment: enum               # primary | adjacency | general
duration_hours: number               # planned duration
participants: list[string]           # role titles only
key_objectives: list[string]
related_campaigns: list[string]
related_surfaces: list[string]
related_recipes: list[string]
deconfliction_code: string           # required for emulation scenarios
loe: enum                            # XS | S | M | L | XL
```

---

## 11. Cross-type validation rules

- **Cross-references must resolve.** Any field listing artifact IDs / paths (`related`, `companion_artifacts`, `related_advisories`, `linked_advisories`, `related_kac_id`, `related_watch_ids`) must point to existing artifacts. A nightly validator script enforces this.
- **No PII.** `created_by`, `decision_owner_role`, `participants` are **role titles**, not personal names.
- **No employer-specific fields.** Adopters who add custom fields use a `x_org_<field>` prefix to avoid collision with future schema extensions.
- **Tags are global.** Tags are flat (no hierarchies); use kebab-case (`ransomware-ecosystem`, not `Ransomware Ecosystem`).

---

## 12. Template snippets

### Dossier (cycle/YYYY-MM-DD-AM.md)

```yaml
---
title: "OMNISCIENT CTI DOSSIER — YYYY-MM-DD AM"
type: dossier
date: YYYY-MM-DD
cycle: YYYY-MM-DD-AM
cycle_type: STANDARD
window_start: YYYY-MM-DDT13:30:00Z
window_end: YYYY-MM-DDT01:30:00Z
window_hours: 12
threatcon: HIGH
threatcon_composite: 0.62
threatcon_infra_adjusted: 0.57
streak_consecutive_high_or_critical: 4
template_version: "1.1"
classification: TLP:GREEN
distribution: "Internal — CTI / Detection / Leadership"
quality: B
validation_status: in_progress
tags: [dossier, BLUF, cti, YYYY-MM]
related: []
companion_artifacts: []
status: draft
created_by: "cti-analyst"
---
```

### Advisory

```yaml
---
title: "ADVISORY — <short slug> (YYYY-MM-DD)"
type: advisory-ingestion
date: YYYY-MM-DD
template_version: "1.1"
classification: TLP:GREEN
distribution: "Internal — CTI / Detection"
status: draft
created_by: "cti-analyst"
tags: [advisory, P1, YYYY-MM]
related: []
source_cycle: YYYY-MM-DD-AM
source_p1_id: P1-NN
priority: P1
pirs: [PIR-3]
threat_actor: []
malware_families: []
campaigns: []
cve_ids: []
mitre_techniques: []
admiralty: B2
corroboration_count: 3
active_exploitation: false
nominal_score: 0.92
infra_adjusted_score: 0.87
detection_status: partial
detection_gap: [SIEM]
ioc_shelf_life_hours: 96
red_team_applicable: true
emulation_loe: M
action_item_ids: []
---
```

### Briefing

```yaml
---
title: "BRIEFING — <audience> — YYYY-MM-DD"
type: briefing
date: YYYY-MM-DD
template_version: "1.1"
classification: TLP:GREEN
distribution: "<audience channel>"
status: draft
created_by: "cti-analyst"
tags: [briefing, YYYY-MM]
related: []
audience: lead
source_cycle: YYYY-MM-DD-AM
duration_minutes: 10
format: spoken
key_judgments: []
asks: []
---
```

### Strategic memo

```yaml
---
title: "MEMO — <topic> (YYYY-MM-DD)"
type: strategic-memo
date: YYYY-MM-DD
template_version: "1.1"
classification: TLP:GREEN
distribution: "Internal — Analyst Lead"
status: draft
created_by: "cti-analyst"
tags: [memo, YYYY-MM]
related: []
memo_kind: posture-shift
source_cycle: YYYY-MM-DD-AM
recommendation: ""
decision_owner_role: "analyst-lead"
decision_due: YYYY-MM-DD
decision_outcome: pending
---
```

### Campaign card

```yaml
---
title: "CAMPAIGN — <CODENAME>"
type: campaign
date: YYYY-MM-DD
template_version: "1.1"
classification: TLP:AMBER
distribution: "Internal — CTI"
status: draft
created_by: "cti-analyst"
tags: [campaign]
related: []
codename: <CODENAME>
first_observed: YYYY-MM-DD
last_touched: YYYY-MM-DD
adversary: []
adversary_tier: criminal
sector_targets: []
geo_targets: []
mitre_techniques: []
cycle_count: 1
linked_advisories: []
linkage_basis: ""
---
```

### Surface, recipe, scenario

Follow the same pattern; use the type-specific fields listed in §§8–10. Always include the common fields from §2.

---

## 13. Validation tooling

A validation script (`scripts/validate-frontmatter.py`) is shipped with the repo. It:

- Asserts presence of required fields per type.
- Asserts enum membership for enum-typed fields.
- Resolves cross-references (`related`, `companion_artifacts`, etc.) to actual files.
- Flags forbidden fields (any field not in the schema produces a `warn`, not an `error`, to allow controlled extension via `x_org_<field>`).

Run it pre-commit or pre-publish:

```bash
python scripts/validate-frontmatter.py vault/
```

> The frontmatter is the contract. The body is the briefing. Break the contract and every Dataview query downstream silently lies; respect the contract and the vault aggregates itself.
