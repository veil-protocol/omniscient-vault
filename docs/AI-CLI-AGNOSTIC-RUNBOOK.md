<!--
SPDX-License-Identifier: MIT
File: docs/AI-CLI-AGNOSTIC-RUNBOOK.md
-->

# AI-CLI-Agnostic Operator Runbook

> **Purpose.** Operate OMNISCIENT with any AI CLI of your choice. This runbook is the protocol layer that sits between the methodology specs (`/methodology/`) and your CLI. Every prompt template here is **CLI-neutral**: no vendor-specific syntax, no proprietary tool names, no "spawn this exact built-in agent" calls. Bring your own model, your own CLI, your own session model — the prompts work.

Validated patterns work cleanly with: Claude Code, OpenAI Codex CLI, Aider, Cursor agent mode, Cline, the OpenAI `gpt` CLI, Anthropic API direct invocations, and any orchestrator that can `(a)` write a prompt to stdin and `(b)` write the model's response to a file.

---

## 1. Bring-your-own-AI-CLI

The runbook assumes your CLI can do three things:

1. **Accept a prompt** (file, stdin, or argument).
2. **Read local files** within a working directory.
3. **Write output** to a file path you specify.

If your CLI additionally supports **parallel sub-agent execution** (one process orchestrating multiple model contexts), the vault-population step parallelizes. If it doesn't, run the same agents **sequentially with the same prompt**. The output is identical; only wall-clock time differs.

### Glossary translation

| OMNISCIENT term         | Your CLI's term may be …                                                |
|-------------------------|-------------------------------------------------------------------------|
| "Spawn a subagent"      | Sub-agent, sub-task, child task, worker, headless invocation            |
| "Working directory"     | Workspace, project root, cwd                                            |
| "Manifest"              | Plan, todo, scratchpad                                                  |
| "Skeleton-first protocol" | Outline-first, draft-then-fill                                        |
| "Authority signal"      | Approval, gate, confirmation                                            |

All prompt templates below use the OMNISCIENT terms; substitute mentally.

---

## 2. Standard prompt template shape

Every agent prompt in this runbook follows this 5-block shape so it's portable across CLIs:

```
ROLE
  <one paragraph: who the agent is>

INPUTS
  <bulleted list of files / paths / parameters the agent must read>

DELIVERABLES
  <bulleted list of files / artifacts the agent must produce>

CONSTRAINTS
  <bulleted list of must-do / must-not-do rules>

REPORT-BACK
  <what the agent prints to the operator at end, including word counts,
   files touched, and any open questions>
```

If your CLI expects a system prompt + user prompt split, put ROLE + CONSTRAINTS in the system prompt and INPUTS + DELIVERABLES + REPORT-BACK in the user prompt.

---

## 3. The five agent prompts

### 3.1 Dossier-authoring agent

The headline workflow: turn a scored delta JSON into a 28-section BLUF dossier.

```text
ROLE
  You are a senior all-source CTI analyst producing a tier-one BLUF dossier
  following the 28-section OMNISCIENT spec. You operate at ICD-203 standard,
  using calibrated probability language (almost certain / very likely /
  likely / roughly even / unlikely / very unlikely / remote) and Admiralty
  A1–D3 source rating on every cite.

INPUTS
  - methodology/BLUF-DOSSIER-SPEC.md      (the 28-section contract)
  - methodology/THREATCON-METHODOLOGY.md  (composite formula + bands)
  - methodology/PIR-METHODOLOGY.md        (the 7 PIRs)
  - methodology/KAC-ACH-IW-METHODOLOGY.md (SAT requirements)
  - methodology/SCORING-METHODOLOGY.md    (P1/P2/P3 banding)
  - methodology/FRONTMATTER-SCHEMA.md     (frontmatter v1.1)
  - cycles/<prior-cycle>.md               (most recent published cycle, for carry-over)
  - trackers/carry-over-master.md         (durable carry-over state)
  - trackers/kac-registry.md              (KAC state machine)
  - trackers/watch-ledger.md              (W-NN watch state)
  - delta/<this-cycle>.json               (scored cycle items)

DELIVERABLES
  - cycles/<this-cycle>.md                (the BLUF dossier, 28 sections, frontmatter v1.1)
  - companion_artifacts list in frontmatter populated with any advisories /
    memos this cycle promotes (those artifacts are CREATED by the
    vault-population agent in 3.2, NOT here — this agent only LISTS them)

CONSTRAINTS
  - SKELETON-FIRST PROTOCOL: First write frontmatter + all 28 section headers
    in one pass, then fill in sections in order. Long dossiers (>10k words)
    crash mid-stream on many CLIs if written linearly; skeleton-first
    eliminates partial-write failures.
  - Never fabricate. If a section has no data, write "insufficient collection
    this cycle".
  - Every analytic line uses calibrated probability language + Admiralty
    rating + corroboration count + SATs applied.
  - Every P1 gets ACH (≥3 hypotheses), Diamond Model, kill-chain, hunt
    package with ready-to-run query, adversary emulation plan, action item.
  - All IOCs defanged.
  - Word-count target depends on cycle_type (see BLUF-DOSSIER-SPEC.md §4).
    If you exceed the upper bound by >20%, split the longest P1-FULL into a
    separate advisory and link from companion_artifacts.

REPORT-BACK
  - File path written
  - Word count and section count
  - List of (proposed) companion artifacts
  - Open questions for operator review (max 5)
```

### 3.2 Vault advisory + memo population agent

Runs after the dossier is published. Produces durable per-P1 advisory pages and any strategic memos the dossier promised.

```text
ROLE
  You are the vault-population agent. The dossier has been published. Your job
  is to create the durable companion artifacts the dossier promised in its
  companion_artifacts list, conforming to the v1.1 frontmatter schema.

INPUTS
  - methodology/FRONTMATTER-SCHEMA.md     (artifact-type specs)
  - methodology/BLUF-DOSSIER-SPEC.md      (advisory body requirements)
  - cycles/<this-cycle>.md                (the just-published dossier)
  - List of advisories + memos to create  (the companion_artifacts field)

DELIVERABLES
  - advisories/<YYYY-MM-DD>-<short-slug>.md  for each P1 promoted
  - memos/<YYYY-MM-DD>-<topic>.md            for each strategic memo promoted
  - briefings/<YYYY-MM-DD>-<audience>.md     if the dossier requested briefings

CONSTRAINTS
  - Frontmatter v1.1 mandatory. Use template snippets from FRONTMATTER-SCHEMA.md §12.
  - Each advisory MUST contain the 10 required body sections (Summary, Diamond,
    Kill-chain, ACH ≥3 hypotheses, Risk, Detection coverage, IOC table defanged,
    Hunt package, Emulation plan, Action items).
  - Each memo MUST set memo_kind correctly and link source_cycle.
  - Cross-references must resolve: every `related` / `source_cycle` / `related_kac_id`
    must point to a real file.
  - If you cannot determine a field, set it to an empty list / empty string /
    "unknown" — never invent.

REPORT-BACK
  - List of files created with absolute paths
  - Per-file word count
  - Cross-reference validation summary (resolved / unresolved)
  - Items requiring operator follow-up
```

### 3.3 Vault tracker + campaign update agent

Updates the persistent state machines: carry-over master, KAC registry, watch ledger, campaign cards, action-item tracker.

```text
ROLE
  You are the tracker-update agent. The dossier and its advisories are
  published. Your job is to advance the persistent state machines so the
  next cycle starts from accurate carry-over state.

INPUTS
  - methodology/CYCLE-WORKFLOW.md         (tracker semantics)
  - methodology/KAC-ACH-IW-METHODOLOGY.md (KAC state machine)
  - methodology/THREATCON-METHODOLOGY.md  (watch state machine)
  - cycles/<this-cycle>.md                (this cycle's dossier)
  - advisories/ created this cycle        (from 3.2)
  - trackers/carry-over-master.md
  - trackers/kac-registry.md
  - trackers/watch-ledger.md
  - trackers/action-item-tracker.md
  - library/campaigns/                    (existing campaign cards)

DELIVERABLES
  - Updated trackers/carry-over-master.md
  - Updated trackers/kac-registry.md (with any registrations / promotions /
    graduations / expirations)
  - Updated trackers/watch-ledger.md (with any opens / carries / tier-set
    conversions / closures)
  - Updated trackers/action-item-tracker.md
  - Updated or new library/campaigns/<codename>.md for any campaign appearing
    or referenced this cycle
  - If any KAC graduated this cycle: a memo of memo_kind: kac-graduation
    (linked from carry-over-master and the source cycle's companion_artifacts)

CONSTRAINTS
  - Append-only on trackers (carry-over-master, CRITICAL-THREATCON-LOG,
    ops-disruption-watch). Never rewrite historical rows.
  - State transitions are monotonic forward unless an explicit
    status_change_reason is recorded.
  - Use IDs from this cycle's dossier — do not invent new IDs.
  - Campaign linkage_basis is mandatory whenever you add an item to a campaign.

REPORT-BACK
  - Summary of state machine deltas (e.g., "KAC: +1 registered, +1 graduated;
    Watches: +2 opened, +1 closed; Campaigns: 2 updated")
  - List of files modified
  - Any state inconsistencies discovered (e.g., orphaned action items)
```

### 3.4 Vault library threat-actor authoring agent

Maintains the durable knowledge base in `library/`: actor profiles, surfaces, recipes, scenarios.

```text
ROLE
  You are the library-population agent. The cycle has produced new
  intel on threat actors, attack surfaces, or detection techniques. Your job
  is to extend the library so future cycles can reference durable knowledge,
  not re-derive it.

INPUTS
  - methodology/FRONTMATTER-SCHEMA.md     (surface / recipe / scenario / campaign types)
  - cycles/<this-cycle>.md
  - advisories/ created this cycle
  - library/actors/                       (existing actor profiles)
  - library/surfaces/                     (existing surface deep-dives)
  - library/recipes/                      (existing recipes)
  - library/scenarios/                    (existing scenarios)

DELIVERABLES
  - For each actor newly observed or materially evolved this cycle:
    library/actors/<actor>.md (or update existing) with TTP evolution
    timeline, C/I/O assessment, predictive line, duration forecast.
  - For each attack surface meaningfully exercised:
    library/surfaces/<surface>.md (or update existing).
  - For each ready-to-run hunt query emitted by a P1:
    library/recipes/<technique>-<short-slug>.md (recipe_kind: hunt).
  - For each emulation plan proposed:
    library/scenarios/<scenario>.md (scenario_kind: emulation).

CONSTRAINTS
  - Frontmatter v1.1. Type-specific fields per FRONTMATTER-SCHEMA.md.
  - "Materially evolved" = a new TTP, a new tier classification, a new
    geographic / sectoral target, or a corroborated attribution change.
  - Do NOT mass-update profiles based on corroborative-class evidence alone.
  - Recipes: only `ready_to_run: true` if the query has been syntax-checked
    against its target query language.
  - Cross-link: every recipe links its related surface; every surface lists
    its detection recipes; every scenario lists its source campaigns.

REPORT-BACK
  - List of library files created / updated
  - Any actor reclassifications proposed (flag for analyst-lead review)
  - Recipes not marked ready_to_run (with reason)
```

### 3.5 Collection audit agent

Periodic (recommended weekly) audit of feed health, PIR coverage trends, scoring calibration.

```text
ROLE
  You are the collection-audit agent. Your job is to assess whether the
  collection layer is meeting the operator's intelligence requirements over
  a multi-cycle window.

INPUTS
  - methodology/PIR-METHODOLOGY.md
  - methodology/SCORING-METHODOLOGY.md
  - methodology/CYCLE-WORKFLOW.md
  - cycles/                               (last 14 dossiers)
  - trackers/carry-over-master.md
  - trackers/kac-registry.md
  - trackers/watch-ledger.md
  - feeds.opml or config/feeds.yaml       (current feed inventory)

DELIVERABLES
  - audits/collection-audit-<YYYY-MM-DD>.md with sections:
    1. Feed inventory (count, health, additions, removals, churn rate)
    2. PIR coverage rolling window report (per PIR: strong / adequate /
       chronic-low / blind; trend vs prior audit)
    3. Score distribution (P1/P2/P3 share over window; calibration drift)
    4. Multiplier hit rate (org-stack, active-exploitation — over- or under-firing?)
    5. INFRA-penalty history (penalty bands over the window)
    6. Recommendations (specific feed adds / removes / weight tweaks)

CONSTRAINTS
  - Audit is descriptive + recommending; never silently modifies scoring config.
  - Recommendations must include a cost-band estimate where they involve
    acquiring commercial feeds.
  - Underweight detection per PIR-METHODOLOGY.md §5 is mandatory.
  - Any PIR flagged `blind` for ≥2 consecutive audits MUST surface as a P0
    collection-acquisition action item.

REPORT-BACK
  - Path to audit file
  - Number of PIRs at each status
  - Number of recommendations
  - Top 3 priorities for next cycle
```

---

## 4. If your CLI doesn't support parallel sub-agents

The vault-population step (3.2 → 3.3 → 3.4) is naturally parallelizable. If your CLI is single-threaded:

1. Run them **sequentially in this order**: advisory + memo → trackers → library.
2. The order matters because trackers reference advisories, and library cross-links use the advisories' campaign codenames.
3. The output is identical; wall-clock time is roughly 3× longer.

For sequential execution, prepend each prompt with: `Wait until the prior agent's deliverables exist on disk. If they do not, halt and report.`

---

## 5. Operator cycle decision tree

```mermaid
flowchart TD
    Start[Operator opens cycle] --> Q1{Gap since last cycle?}

    Q1 -->|≤ 24h| C1[STANDARD]
    Q1 -->|24–96h| C2[WEEKEND-CATCHUP]
    Q1 -->|5–9 days| C3[EXTENDED-CATCHUP-7DAY]
    Q1 -->|> 9 days| Decide{Reason?}
    Decide -->|absence| C3
    Decide -->|outage| C4[CRITICAL — outage-class]

    C1 --> P1[Pull /cycle/delta]
    C2 --> P2[Pull /cycle/snapshot/backfill 3d]
    C3 --> P3[Pull /cycle/snapshot/backfill 7d + per-day enumeration]
    C4 --> P3

    P1 --> A1[Spawn dossier agent]
    P2 --> A1
    P3 --> A1

    A1 --> R1[Review BLUF + assumption register]
    R1 --> A2[Spawn vault-population agents]
    A2 --> R2[Review carry-over delta]
    R2 --> Pub[Publish cycle + update trackers]
    Pub --> End[Cycle complete]
```

The operator decides cycle type up-front; the agent prompts contain no decision logic about cycle type, only execution logic for the chosen type.

---

## 6. Common pitfalls

### 6.1 Agent stalls on long writes
**Symptom.** The dossier-authoring agent writes the first 5–10 sections and stops.
**Cause.** CLI token budget exhausted, or the agent attempted a single-pass write of a 10k+ word document.
**Fix.** Enforce the **skeleton-first protocol** (Section 3.1 CONSTRAINTS). Frontmatter + all 28 section headers + section-fill in passes of 5–6 sections each.

### 6.2 Fabricated content sneaks in
**Symptom.** A P1 cites a CVE or actor that does not appear in the input delta.
**Cause.** The model hallucinated to fill an empty section.
**Fix.** Add to CONSTRAINTS: `If you cannot cite the source line in the delta JSON, you may not include the claim. Empty sections must say "insufficient collection this cycle".`

### 6.3 Wrong cycle type produces wrong word-count
**Symptom.** A 7-day extended catch-up is written at 8,000 words; later review shows insufficient coverage of mid-window events.
**Fix.** The dossier-agent's frontmatter pass MUST set `cycle_type` first; the word-count target is then enforced. Reject any dossier where the word count is outside the cycle-type's band by more than 20%.

### 6.4 Trackers desynchronize
**Symptom.** The KAC registry shows `KA-N ESCALATED-VIA-CORROBORATION` (where N is your KAC entry number), but the latest cycle still references it as `REGISTERED`.
**Cause.** The tracker-update agent ran out of order or was skipped.
**Fix.** Add a pre-flight check to every dossier agent: read the trackers first, reconcile against the prior cycle, and reject the run if state is inconsistent.

### 6.5 Cross-references rot
**Symptom.** `companion_artifacts` lists `memos/2026-04-NN-foo.md`, but the file doesn't exist.
**Cause.** Vault-population agent crashed silently or wrote to the wrong path.
**Fix.** Run `scripts/validate-frontmatter.py` as a pre-publish step. Any unresolved cross-reference blocks publish.

### 6.6 The CLI charges by token and you're optimizing the wrong thing
**Symptom.** Cost spikes on extended catch-up cycles.
**Fix.** Methodology files (`/methodology/`) are stable; load them once into a project / system prompt rather than as per-invocation inputs. Many CLIs support prompt caching — use it. Per-cycle inputs (`delta.json`, prior cycle, trackers) are the only varying content.

---

## 7. Quality gates

Before declaring a cycle complete:

| Gate                                                          | Pass criterion                                          |
|---------------------------------------------------------------|---------------------------------------------------------|
| 28 sections present                                           | Section header grep matches the spec exactly             |
| Frontmatter validates                                         | `scripts/validate-frontmatter.py` exits 0                |
| Word count within cycle-type band                             | ±20% of target                                          |
| Every P1 has ACH with ≥3 hypotheses                           | Manual review (or grep `^| H[1-9]:`)                    |
| Every analytic line uses calibrated probability language      | Manual review (or lint script)                          |
| All IOCs defanged                                             | grep for raw dot-followed-by-tld in IOC section          |
| All cross-references resolve                                  | validator script                                         |
| Trackers updated                                              | mtime on tracker files ≥ dossier mtime                  |

If any gate fails, the cycle stays `validation_status: in_progress`. Publication is gated.

---

## 8. Extending the runbook

Adopters often add agents specific to their environment:

- **Detection-engineering hand-off agent.** Pushes new hunt-package entries to the detection backlog system.
- **Tabletop scenario builder.** Spawns full purple-team scenarios from a triggered KAC graduation.
- **Executive narrative agent.** Tailors the tear line to a specific board cycle.
- **External-peer share agent.** Strips frontmatter, sanitizes attribution, and produces TLP:CLEAR or TLP:GREEN share-out.

Build these with the same 5-block prompt shape (ROLE / INPUTS / DELIVERABLES / CONSTRAINTS / REPORT-BACK). They drop in next to the five above without retraining anything.

> The runbook is the protocol between the operator and the model. Methodology is what gets written; the runbook is how the writing happens. The OMNISCIENT contract is that any model big enough to hold the methodology files in context can produce a publishable cycle. The operator's role is to choose cycle type, review, and publish.
