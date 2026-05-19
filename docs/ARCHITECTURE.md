<!--
SPDX-License-Identifier: MIT
File: docs/ARCHITECTURE.md
-->

# Architecture

> **Purpose.** Explain what the stack is, how data flows, why the design choices are what they are, and where to extend it. OMNISCIENT is opinionated by design — opinionated stacks compose; DIY stacks rot. This document describes both the opinions and the extension points so you can adopt the opinions without inheriting the assumptions.

---

## 1. The 9-layer intelligence coverage model

Every CTI program needs to cover nine layers of intelligence surface. OMNISCIENT bakes the layer model into both the PIR template and the feed inventory.

```mermaid
flowchart TD
    L9[9. Strategic / Geopolitical] --> L8
    L8[8. Regulatory / Legal] --> L7
    L7[7. Sector / Adjacency Peer] --> L6
    L6[6. Adversary Ecosystem<br/>actors, affiliates, IABs] --> L5
    L5[5. Capability / TTP] --> L4
    L4[4. Vulnerability / Exploit] --> L3
    L3[3. Vendor / Stack Specific] --> L2
    L2[2. IOC / Tactical] --> L1
    L1[1. Internal Telemetry<br/>your own systems]
```

| Layer | Coverage                                | Default sourcing                                                       |
|-------|------------------------------------------|------------------------------------------------------------------------|
| 1     | Internal telemetry (SIEM, EDR, IdP)     | **Not in repo** — your security data lake                              |
| 2     | IOC / tactical (hashes, IPs, domains)   | Open IOC feeds, vendor IOC pages                                       |
| 3     | Vendor / stack-specific                  | Vendor PSIRT/MSRC RSS, vendor security blogs                          |
| 4     | Vulnerability / exploit                  | NVD, CISA KEV, exploit-DB watchlists, vendor advisories               |
| 5     | Capability / TTP                         | MITRE ATT&CK updates, researcher blogs, tradecraft writeups           |
| 6     | Adversary ecosystem                      | Threat-actor profile updates, IAB chatter summaries, leak-site OSINT  |
| 7     | Sector / adjacency peer                  | Sector ISAC public feeds, peer-disclosure tracking, breach trackers   |
| 8     | Regulatory / legal                       | Government cyber-rule feeds, enforcement bulletins                    |
| 9     | Strategic / geopolitical                 | Geopolitical analysis outlets, nation-state activity summaries        |

The `omniscient-cti-feeds.opml` shipped at the repo root covers layers 2–9. Layer 1 is your job (per `methodology/CYCLE-WORKFLOW.md` §1, internal-telemetry indicators in the I&W matrix default `UNLIT` until you wire your own pipeline).

The PIR template (`methodology/PIR-METHODOLOGY.md` §2) maps to these layers — PIR-3 dominantly hits layer 4, PIR-4 dominantly hits layers 6–9, etc.

---

## 2. Data flow

```mermaid
flowchart LR
    A[RSS Feeds<br/>~360 sources] --> B[Miniflux<br/>reader]
    B --> C[cti-feed-api<br/>scoring service]
    C --> D[SQLite<br/>cache]
    C --> E[Score JSON<br/>per item]
    E --> F[Cycle delta endpoint<br/>/cycle/delta]
    F --> G[AI agent<br/>triage + author]
    G --> H[BLUF dossier<br/>cycles/YYYY-MM-DD.md]
    H --> I[Vault-population agents<br/>parallel]
    I --> J[Advisories<br/>Memos<br/>Trackers<br/>Library]
    J --> K[Obsidian vault<br/>Dataview cockpits]
    K -.->|next cycle| F
```

### Step-by-step

1. **RSS feeds** are pulled by Miniflux on a per-feed cadence (default 1h, faster for high-velocity sources).
2. **cti-feed-api** dequeues new items, runs entity extraction (CVE IDs, actor names, malware families, MITRE techniques, products, IOCs), and computes the composite score per `methodology/SCORING-METHODOLOGY.md`.
3. **Scored items** are cached in SQLite with their component breakdowns; the cache is the source of truth for `/cycle/delta` queries.
4. **The AI agent** (per `docs/AI-CLI-AGNOSTIC-RUNBOOK.md`) pulls the delta, authors the BLUF dossier, then triggers vault-population agents.
5. **The vault** (markdown + frontmatter v1.1) is the durable artifact store. Obsidian Dataview reads the frontmatter to render cockpit views (P1 tracker, KAC registry, watch ledger, action items).

### Re-entry

The next cycle starts by reading the prior cycle and the trackers (`carry-over-master`, `kac-registry`, `watch-ledger`), so state persists across cycles without external orchestration.

---

## 3. Containerization

The ingestion stack is composed of three containers:

| Container       | Image / language                  | Purpose                                                |
|-----------------|------------------------------------|--------------------------------------------------------|
| `reader`        | `miniflux/miniflux:latest`        | RSS pull + feed-health tracking                        |
| `reader-db`     | `postgres:16-alpine`              | Miniflux backend                                       |
| `cti-feed-api`  | Python 3.12 + FastAPI + SQLite    | Scoring + entity extraction + delta + audit endpoints  |

Optional:

| Container       | Purpose                                                                          |
|-----------------|----------------------------------------------------------------------------------|
| `dedup-cache`   | Redis cache for cross-cycle dedup keys                                            |
| `prometheus`    | Stack metrics                                                                     |
| `grafana`       | Operator dashboard for feed health + score distribution                          |

### Why these choices

- **Miniflux over self-rolled.** A mature open-source reader is one less thing to maintain; its per-feed fetch tracking is the foundation of the feed-health indicators.
- **SQLite over Postgres for cti-feed-api.** Per-item read patterns are mostly point-lookups by `link` hash; SQLite + FTS5 is fast enough for the corpus sizes a single program produces (hundreds of thousands of items, not billions).
- **FastAPI over Flask.** Pydantic models match the JSON schema we already use for `delta.json`; one less serialization layer.
- **No Kafka, no Spark, no orchestrator.** A single-operator program does not need them. If you're scoring >100k items/day, swap SQLite for Postgres and add a queue — but resist anything heavier until the corpus demands it.

---

## 4. Why opinionated vs DIY

A DIY CTI program ends up rebuilding 90% of OMNISCIENT badly:

- The reader gets written from scratch and is buggy.
- The scoring formula gets re-invented per-analyst and is inconsistent.
- The PIR template doesn't exist; items pile up by "interesting".
- The dossier becomes a chat log, not a product.
- Trackers live in spreadsheets that nobody updates.
- The monthly rollup never happens because there's no contract for what it contains.

OMNISCIENT's opinions are calibrated to one specific shape of work:

- **Operator-mode.** A single analyst or small team running daily cycles, not a 24×7 fusion center.
- **OSS-first.** No paid feeds in the default stack; the scoring layer is purpose-built to extract maximum signal from open sources.
- **AI-CLI-agnostic.** The methodology is human-and-model-readable; either party can pick up where the other stopped.
- **Markdown-native vault.** Dataview is the cockpit; no database to migrate, no schema to lock in.

The opinions are tunable (PIRs, weights, sector presets, custom PIRs, custom KAC categories, custom artifact types) but not skippable.

---

## 5. Extension points

OMNISCIENT is designed to be extended at six well-defined seams.

### 5.1 Custom PIRs

Add an 8th, 9th, 10th PIR in `config/pirs.yaml`. See `methodology/PIR-METHODOLOGY.md` §6 for the protocol. The scoring layer reads PIR weights at startup; restart `cti-feed-api` after the change.

### 5.2 Custom KAC categories

KAC entries default to free-form titles. Adopters often add a `category` field (e.g., `supply-chain`, `identity`, `nation-state`) to slice the registry. To extend:

- Add `category: enum` to the KAC tracker frontmatter.
- Update `methodology/KAC-ACH-IW-METHODOLOGY.md` §1.1 in your local fork.
- Extend the tracker-update agent prompt to set the field.

### 5.3 Custom artifact types

The frontmatter schema (`methodology/FRONTMATTER-SCHEMA.md`) defines 8 types. Add a 9th by:

- Defining its required + optional fields in a fork of the schema doc.
- Adding a template snippet in §12.
- Updating `scripts/validate-frontmatter.py` to know the new type.

Use `x_org_<field>` prefix on any organization-specific fields you add to *existing* types (the validator only warns, doesn't fail, on unknown `x_*` fields).

### 5.4 Custom multipliers

The default scoring layer has two multiplicative bonuses (org-stack ×1.5, active-exploitation ×1.3). Adopters add custom multipliers by:

- Declaring them in `config/scoring.yaml`.
- Updating `methodology/SCORING-METHODOLOGY.md` §4 in your fork.
- Restarting `cti-feed-api`.

Multipliers MUST be applied **after** the base sum and **before** decays / penalties (see Scoring §§4–6).

### 5.5 Custom feed source

Add to `omniscient-cti-feeds.opml` or import directly into the reader UI. New sources should be classified by:

- **Layer** (which of the 9 layers it serves).
- **Default Admiralty** (A / B / C / D).
- **Cadence** (low / moderate / high velocity).

The collection audit agent (runbook §3.5) tracks per-feed contribution; sources that never contribute to any P1 over 30 days are flagged for removal.

### 5.6 Custom export integration

The dossier's IOC appendix (Section 27) and the monthly hunt KQL package are designed to be machine-parseable. Build integrations by:

- Writing a small script that reads `cycles/*.md` + `hunts/*.md` and pushes to your SIEM, TIP, or detection backlog.
- Triggering it post-publish via the `validation_status: published` frontmatter change.

Example: a 30-line Python script that pulls every IOC table out of the latest cycle and pushes them to MISP via its REST API.

---

## 6. Performance characteristics

| Workload                              | Resource                            | Typical                          |
|---------------------------------------|-------------------------------------|----------------------------------|
| RSS pulls (360 feeds, 1h cadence)     | Miniflux + Postgres                 | ~5% of 1 CPU; ~500 MB RAM        |
| Scoring + entity extraction           | cti-feed-api (Python)              | ~15% of 1 CPU at steady-state    |
| SQLite cache (90 days retention)      | Disk                                | ~2 GB                            |
| 12-hour delta query                   | `/cycle/delta?window=12h`           | ~200 ms                          |
| 7-day backfill query                  | `/cycle/snapshot/backfill`          | ~2–5 s                           |
| Full corpus re-score                  | `/admin/rescore?days=7`             | ~30–90 s                         |
| AI dossier authoring (STANDARD)       | Your CLI                            | 5–15 minutes wall, ~30–80k tokens|
| AI dossier authoring (EXTENDED 7-DAY) | Your CLI                            | 15–30 minutes wall, ~80–200k tokens|

The stack runs comfortably on a small VM (2 vCPU / 4 GB RAM / 20 GB disk).

---

## 7. Failure modes and recovery

| Failure                          | Detection                                   | Recovery                                                  |
|----------------------------------|---------------------------------------------|-----------------------------------------------------------|
| Miniflux pulls failing for a feed | `parsing_error_count > 0`                  | Surface in next collection audit; disable if persistent   |
| cti-feed-api crash               | Health endpoint 500                         | `docker compose restart cti-feed-api`; SQLite is durable  |
| SQLite corruption                | Score queries return malformed data         | Restore from backup; re-run `rescore` for missing window  |
| Postgres corruption              | Miniflux UI errors                          | Restore from `pg_dump`; re-import OPML if needed          |
| AI CLI session crash mid-dossier | Partial cycles/YYYY-MM-DD.md file           | Resume with skeleton-first protocol (runbook §6.1)        |
| Frontmatter drift                | `scripts/validate-frontmatter.py` fails    | Fix flagged files; never silence the validator            |
| Tracker desynchronization         | Cycle pre-flight reconciliation fails       | Halt cycle; manually reconcile; document in ops-disruption-watch |

Backups: nightly `pg_dump` for reader, nightly SQLite copy for cti-feed-api, daily git commit of the vault repo. The vault git history is the audit log of record.

---

## 8. Security considerations

- **The vault is intelligence.** Treat the repo as TLP:AMBER+ at minimum; don't publish to a public remote without redaction tooling.
- **The scoring API has no authentication by default.** Bind to localhost or put it behind an auth proxy if reachable.
- **The reader has admin credentials.** Set them in `.env`; never commit them.
- **AI prompts include vault content.** Use a CLI / model whose data-handling policy is acceptable for your classification level. Local models (Ollama, llama.cpp) for the highest classifications.

---

## 9. Comparison to adjacent tooling

| Tool                       | What it does                                  | Why OMNISCIENT exists alongside                                            |
|----------------------------|------------------------------------------------|------------------------------------------------------------------------------|
| OpenCTI / MISP             | Structured CTI storage + sharing               | OMNISCIENT is the *producer* upstream of these; export integrations connect |
| Recorded Future / Mandiant | Paid intel platforms                           | OMNISCIENT is the OSS-first complement; ingests their RSS where available  |
| Threat-actor wikis         | Static reference                               | OMNISCIENT's `library/actors/` is the working profile, not the encyclopedia |
| Generic RSS readers        | Pull articles                                  | OMNISCIENT scores + extracts entities + maps to PIRs                       |
| Generic LLM chat           | Q&A on a feed                                  | OMNISCIENT produces an *intelligence product*, not a conversation log       |

> The architecture is small on purpose. Three containers, a markdown vault, an OPML, and an AI CLI of your choice. The complexity lives in the methodology, where it belongs.
