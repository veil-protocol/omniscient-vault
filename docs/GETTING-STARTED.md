<!--
SPDX-License-Identifier: MIT
File: docs/GETTING-STARTED.md
-->

# Getting Started

> **Purpose.** Get from a fresh clone of `omniscient-vault` to your first published BLUF dossier. Three setup horizons: **10 minutes** (default sector, default PIRs, default keywords), **30 minutes** (customized for your sector and tech stack), and **steady-state daily** (15–30 minutes operator time per cycle).

This guide is intentionally opinionated. The defaults work; tune later.

---

## 1. Prerequisites

| Requirement                                | Notes                                                                            |
|--------------------------------------------|----------------------------------------------------------------------------------|
| Docker + Docker Compose                    | For the ingestion stack (RSS reader + scoring API)                              |
| An AI CLI of your choice                   | Anything that can read prompts + files and write files (see runbook §1)         |
| Obsidian (recommended) or any markdown editor | The vault is markdown; Obsidian Dataview is what powers the cockpit views     |
| An OPML file of CTI RSS feeds              | One ships with the repo at the root: `omniscient-cti-feeds.opml`                |
| ~4 GB disk for the container stack         | Reader + scoring API + cache                                                    |
| Bash or zsh                                | Cycle scripts are POSIX shell                                                   |

Optional:

- **Prompt caching** in your CLI (cheap context reuse for the methodology files).
- **A dedicated scratch repo** for cycle artifacts (separate from the methodology code).

---

## 2. The 10-minute setup

This gets you to a first cycle using all defaults.

### 2.1 Clone and configure

```bash
git clone https://github.com/<org>/omniscient-vault.git
cd omniscient-vault
cp config/keywords.example.yaml config/keywords.yaml
cp config/pirs.example.yaml config/pirs.yaml
cp config/feeds.example.yaml config/feeds.yaml
```

`keywords.example.yaml` ships with **financial services** defaults (matches the README's reference deployment). If your sector is different, switch presets at the 30-minute mark (§3) — but for the first cycle, run with what's there to validate the pipeline.

### 2.2 Bring up the ingestion stack

```bash
cd ingestion-stack
docker compose up -d
docker compose ps              # all services should be healthy within 60s
```

This brings up:

- A feed reader (default: Miniflux) with PostgreSQL backend.
- The cti-feed-api scoring service (FastAPI + SQLite cache).
- A redis-backed dedup cache.

### 2.3 Import the OPML

```bash
# Browser path:
#   http://localhost:8080  → Settings → Feeds → Import → upload omniscient-cti-feeds.opml

# CLI path:
docker compose exec reader miniflux-cli -import /opml/omniscient-cti-feeds.opml
```

Feed import takes ~5 minutes for the default ~360-feed OPML. The reader pulls articles continuously; first usable scoring window is ~30 minutes after import.

### 2.4 First cycle

Once the feed reader has been pulling for ~30 minutes:

```bash
# 1. Pull the scored delta
mkdir -p cycles
curl -s "http://localhost:8000/cycle/delta?window=12h" \
  -o cycles/$(date +%F)-AM/delta.json

# 2. Hand the cycle to your AI CLI using the dossier-authoring prompt from
#    docs/AI-CLI-AGNOSTIC-RUNBOOK.md §3.1
your-ai-cli --prompt docs/prompts/dossier-author.txt \
            --input  cycles/$(date +%F)-AM/delta.json \
            --output cycles/$(date +%F)-AM.md

# 3. Review the BLUF (Section 6 of the dossier) and the assumption register
$EDITOR cycles/$(date +%F)-AM.md

# 4. If satisfied, run the vault-population agents (3 prompts from runbook §3.2-3.4)
#    Each populates a different slice (advisories/memos, trackers, library).
```

Total wall-clock: ~30–45 minutes for the first cycle (longer review pass while you learn the format). Subsequent cycles: 15–25 minutes.

---

## 3. The 30-minute setup

Customize for your sector and your actual tech stack. Run this **after** the 10-minute setup works.

### 3.1 Choose your sector preset

Open `methodology/SCORING-METHODOLOGY.md` §3 — five presets are documented:

- Financial services
- Healthcare / HDOs
- Defense industrial base
- Tech / SaaS
- Manufacturing / OT

Copy the preset block into `config/keywords.yaml` under `sector_keywords:`. This drives `sector_relevance` in the scoring formula.

### 3.2 Customize `ORG_STACK_KEYWORDS`

This is the dial that converts a generic feed into operator-relevant intel. In `config/keywords.yaml`, populate `org_stack_keywords:` with the actual vendor / product names in your production environment. Use `methodology/SCORING-METHODOLOGY.md` §2.1 as the category checklist:

```yaml
org_stack_keywords:
  - <your IdP vendor>
  - <your MFA vendor>
  - <your EDR vendor>
  - <your perimeter / SSLVPN vendor>
  - <your cloud tenant / hyperscaler>
  - <your email / collab tenant>
  - <your helpdesk / RMM platform>
  - <your CI/CD platform>
  - <your SCM platform>
  ...
```

Avoid generic terms (`AD`, `VPN`) — they over-tag. Aim for 15–40 specific entries.

### 3.3 Customize PIRs

Open `config/pirs.yaml`. The 7-PIR template is loaded by default with financial-services language. Edit the prose to match your sector — the **slot semantics** (PIR-1 = sector ransomware, PIR-2 = identity, etc.) are stable; only the *content* changes. See `methodology/PIR-METHODOLOGY.md` §3 for sector-specific text presets.

If you want to add an 8th PIR (e.g., supply-chain, OT), follow `methodology/PIR-METHODOLOGY.md` §6.

### 3.4 Set classification + distribution defaults

In `config/vault.yaml`:

```yaml
defaults:
  classification: TLP:GREEN
  distribution: "Internal — CTI / Detection / Leadership"
  author_role: "cti-analyst"          # role title, never personal name
  reviewer_role: "analyst-lead"
```

These populate the frontmatter of new artifacts. Override per-cycle as needed.

### 3.5 Re-score with the customized config

```bash
# Re-score the last 7 days against your new keywords / PIRs:
curl -s -X POST "http://localhost:8000/admin/rescore?days=7"
```

Inspect a few items to verify your `ORG_STACK_KEYWORDS` are matching the way you expect. If your perimeter vendor isn't tagging items you'd expect, check word boundaries and capitalization.

### 3.6 Run your first sector-customized cycle

Same flow as §2.4. Compare the BLUF to the default-config run — you should see noticeably higher relevance.

---

## 4. The steady-state daily cycle

After your stack is running and customized, a cycle is **15–30 minutes** of operator time. Most of the work is delegated to the agents in the runbook.

| Step                              | Operator time |
|-----------------------------------|---------------|
| Pull delta + open prior dossier   | 1 min         |
| Spawn dossier-authoring agent     | 0 min (agent runs ~5–15 min wall) |
| Skim BLUF + assumption register   | 5–10 min      |
| Edit / clarify if needed          | 0–5 min       |
| Spawn vault-population agents     | 0 min (agent runs ~3–8 min wall) |
| Quick review of trackers delta    | 2–3 min       |
| Mark cycle published              | 1 min         |
| **Total**                         | **15–25 min** |

See `methodology/CYCLE-WORKFLOW.md` for the full cycle taxonomy (STANDARD / WEEKEND-CATCHUP / EXTENDED-CATCHUP-7DAY / CRITICAL / MONTHLY-ROLLUP).

---

## 5. Troubleshooting

### Stack health checks

```bash
# Reader healthy?
curl -s http://localhost:8080/healthcheck

# Scoring API responsive?
curl -s http://localhost:8000/health

# Last successful feed fetch?
curl -s http://localhost:8080/v1/feeds | jq '.[] | {title, checked_at, parsing_error_count}' | head -40

# Score-cache backlog?
curl -s http://localhost:8000/admin/queue-depth
```

### Common errors

| Symptom                                                   | Likely cause                                                   | Fix                                                                                       |
|-----------------------------------------------------------|----------------------------------------------------------------|-------------------------------------------------------------------------------------------|
| `delta.json` returns 0 items                              | Reader hasn't pulled anything yet, or window too small         | Wait 30 min after OPML import; widen window with `?window=24h`                            |
| `delta.json` returns exactly 5000 items                   | API cap reached                                                | Use `/cycle/snapshot/backfill` per `methodology/CYCLE-WORKFLOW.md` §3                     |
| Many feeds show `parsing_error_count > 5`                 | Source feeds rotting / format changes                          | Disable in reader; surface in next collection audit                                       |
| Score distribution heavily P3                             | `ORG_STACK_KEYWORDS` too narrow, or sector preset mismatch     | Re-run §3.2 / §3.1                                                                        |
| Score distribution mostly P1                              | Active-exploitation multiplier over-firing OR keywords too broad | Inspect a few P1s; tighten word-boundary matching                                       |
| Dossier agent stops mid-write                             | Long-write failure                                             | Enforce skeleton-first protocol (runbook §6.1)                                            |
| Frontmatter validator fails                               | Cross-reference points to a nonexistent file                   | Check `companion_artifacts` and `related` for typos                                       |

### Sourcing-degradation diagnostics

The collection audit agent (runbook §3.5) automates this; for ad-hoc inspection:

```bash
# How many feeds offline ≥24h?
curl -s http://localhost:8080/v1/feeds \
  | jq '[.[] | select(.parsing_error_count > 0 or (.checked_at | fromdate) < (now - 86400))] | length'

# PIR coverage rolling 7-day:
curl -s "http://localhost:8000/audit/pir-coverage?days=7" | jq

# Spike-detection report:
curl -s "http://localhost:8000/audit/spikes?days=7" | jq
```

If feeds offline ≥24h exceeds **20% of total feeds for ≥3 cycles**, INFRA degradation is `chronic-class` and the next dossier MUST trigger CISO-pathway escalation per `methodology/CYCLE-WORKFLOW.md` §6.

---

## 6. What's next

1. Read `methodology/BLUF-DOSSIER-SPEC.md` end-to-end so you know what the dossier looks like before you read your first auto-generated one.
2. Read `methodology/CYCLE-WORKFLOW.md` to see how WEEKEND-CATCHUP and EXTENDED-CATCHUP-7DAY differ from STANDARD.
3. Read `docs/AI-CLI-AGNOSTIC-RUNBOOK.md` §3 to understand the 5 agent prompts and tailor them to your CLI.
4. Set a calendar reminder for the first monthly rollup — that is the cycle that produces the strategic value, not the daily cycles.
5. Wire up your own briefing channel (Section 28's verbal-briefing script is the seed).

---

## 7. Asking for help

- `methodology/` — every methodology question.
- `docs/ARCHITECTURE.md` — every "why is the stack like this" question.
- `docs/AI-CLI-AGNOSTIC-RUNBOOK.md` — every agent-prompt question.
- GitHub Issues — collection bugs, scoring math bugs, frontmatter validator bugs.
- Discussions — sector-preset extensions, custom PIR designs, integration patterns.

> The first cycle is the hardest. The tenth cycle takes 20 minutes. The hundredth produces the monthly rollup that justifies the entire program.
