# Omniscient Vault

**Turnkey AI-CLI-driven CTI intelligence pipeline — from RSS feeds to operator-ready briefings, structured into an Obsidian vault.**

Clone the repo, point your AI CLI of choice at it, and start producing daily CTI dossiers, cycle-delta briefings, campaign cards, threat-actor library entries, and strategic memos — all from a 359-feed curated OSINT collection.

Built for red team operators, CTI analysts, SOC L3s, and security researchers who want a full intelligence-lifecycle stack instead of just another feed reader.

---

## What's in the box

| Tier | Path | Purpose |
|---|---|---|
| **Feeds** | uses [`veil-protocol/omniscient-cti`](https://github.com/veil-protocol/omniscient-cti) | 359 curated RSS/Atom feeds across 29 categories — OPML imported into Miniflux |
| **Ingestion stack** | `ingestion-stack/` | Docker-compose: Miniflux + FlareSolverr + browserless + Tor + Redis + Postgres + `cti-feed-api` (scoring) + `universal-ingest` (WAF/Tor broker) |
| **Methodology** | `methodology/` | BLUF dossier spec (28 sections) · PIR weighting · THREATCON computation · KAC/ACH/I&W matrix · scoring formula · cycle workflow · frontmatter v1.1 schema |
| **Vault template** | `vault-template/` | Empty Obsidian vault scaffold with Dataview-driven cockpit, 9 artifact templates, per-folder READMEs, and 7 in-vault operator guides under `vault-template/_docs/` |
| **Examples** | `examples/` | One fully synthetic worked cycle (`2099-12-31`) showing artifact shapes + 5 copy-pastable Dataview snippets |
| **Operator runbook** | `docs/AI-CLI-AGNOSTIC-RUNBOOK.md` | Agent-prompt templates for Claude Code / Codex / Aider / Cursor / Cline / any AI CLI |
| **Getting started** | `docs/GETTING-STARTED.md` | 10-minute setup → first cycle |
| **Architecture** | `docs/ARCHITECTURE.md` | System design, data flow, extension points |

---

## Vault Usage Documentation

Seven in-vault operator guides live under `vault-template/_docs/`. Open them inside Obsidian after `File → Open Vault`.

| Doc | Purpose |
|---|---|
| [`OBSIDIAN-PLUGIN-GUIDE.md`](vault-template/_docs/OBSIDIAN-PLUGIN-GUIDE.md) | Every essential / recommended / optional plugin with install steps, required settings, and gotchas |
| [`VAULT-STRUCTURE-RATIONALE.md`](vault-template/_docs/VAULT-STRUCTURE-RATIONALE.md) | Why six work-stream folders, prefix conventions, naming rules, anti-patterns, and a folder-hierarchy diagram |
| [`LINKING-CONVENTIONS.md`](vault-template/_docs/LINKING-CONVENTIONS.md) | Wikilinks, aliases, embedded notes, block refs, MOCs, graph view, tags-vs-links, and the cycle→library link mesh |
| [`DATAVIEW-COOKBOOK.md`](vault-template/_docs/DATAVIEW-COOKBOOK.md) | 20+ copy-pastable query patterns powering the cockpit + trackers, plus performance and debugging guidance |
| [`TEMPLATER-COOKBOOK.md`](vault-template/_docs/TEMPLATER-COOKBOOK.md) | Dynamic templates, user scripts, folder-template config, frontmatter automation, and canonical workflow templates |
| [`DAILY-DRIVER-WORKFLOW.md`](vault-template/_docs/DAILY-DRIVER-WORKFLOW.md) | Hotkeys, Quick Switcher, command palette, workspaces, search-driven recall, and the cycle authoring step-by-step |
| [`CUSTOMIZATION-GUIDE.md`](vault-template/_docs/CUSTOMIZATION-GUIDE.md) | Themes, CSS snippets, sync options (Obsidian Sync / Syncthing / git), backup strategy, and performance tuning |

---

## Quick start (10 minutes)

```bash
# 1. Clone
git clone https://github.com/veil-protocol/omniscient-vault.git
cd omniscient-vault

# 2. Spin up the ingestion stack
cd ingestion-stack
cp .env.example .env       # then edit .env — set strong passwords
docker compose up -d
./scripts/healthcheck.sh   # all 8 containers should report healthy

# 3. Import the 359-feed OPML
curl -L https://raw.githubusercontent.com/veil-protocol/omniscient-cti/main/omniscient-cti-feeds.opml \
  -o /tmp/feeds.opml
./scripts/import-opml.sh /tmp/feeds.opml

# 4. Wait ~30 minutes for Miniflux to pull first round of entries
# 5. Test the scoring API
curl http://localhost:8200/healthz
curl http://localhost:8200/cycle/last-24h?min_priority=P2 | jq .

# 6. Open the vault template in Obsidian
#    File → Open Vault → select ./vault-template/
#    Install required plugins: Dataview, Templater

# 7. Run your first cycle with your AI CLI
#    See docs/AI-CLI-AGNOSTIC-RUNBOOK.md for agent-prompt templates
```

---

## Bring your own AI CLI

Works with anything that can spawn subagents and write files:

- **Anthropic Claude Code** — primary author target; works out of the box
- **OpenAI Codex / gpt-cli** — works with the runbook's CLI-neutral prompt shape
- **Aider** — works in `--architect` mode for the dossier step
- **Cursor** — works via composer + agent mode
- **Cline (VS Code)** — works with the agent-prompt templates
- **Direct API** (Anthropic / OpenAI / Mistral / others) — see `docs/AI-CLI-AGNOSTIC-RUNBOOK.md` §3 for raw-API harness sketch

The methodology is CLI-agnostic. The agent-prompt templates use a 5-block shape (ROLE / INPUTS / DELIVERABLES / CONSTRAINTS / REPORT-BACK) that any reasonably-capable AI CLI can follow.

---

## Daily cycle

```
┌─────────────────────────────────────────────────────────────────┐
│  RSS feeds → Miniflux → cti-feed-api scoring → JSON delta       │
│       ↓                                                          │
│  AI-CLI agent: triage P1/P2/P3, author 28-section BLUF dossier  │
│       ↓                                                          │
│  AI-CLI agents (parallel): populate vault                       │
│    • Advisory ingestion notes (one per P1)                      │
│    • Cycle delta brief                                          │
│    • Strategic-memo SEEDs (for P0 action items)                 │
│    • Tracker updates (carry-over, CVE, actor tempo)             │
│    • Campaign cards (new + reinforced)                          │
│    • Library entries (threat actors, malware families)          │
│       ↓                                                          │
│  Operator review (15-30 min) → executive briefing               │
└─────────────────────────────────────────────────────────────────┘
```

Cycle types (see `methodology/CYCLE-WORKFLOW.md`):
- **Standard** (24h window): 7,000-9,000 word dossier
- **Weekend-catchup** (3-day window): 8,000-10,000 word dossier
- **Extended-catchup** (7-day window): 10,000-13,000 word dossier
- **CRITICAL** (escalation cycle): 8,000-10,000 word dossier + tier-set escalation runbook

---

## What this is NOT

- **Not a SIEM** — this is operator intelligence production, not log aggregation
- **Not a TIP** — this is structured analysis tradecraft, not IOC export to MISP/OpenCTI (though you can pipe IOCs out)
- **Not a feed reader replacement** — Miniflux IS the feed reader; this adds the analysis + structuring layer on top
- **Not turnkey for non-AI users** — the cycle assumes you have an AI CLI; manual operation possible but defeats the purpose

---

## Related repos

- [`veil-protocol/omniscient-cti`](https://github.com/veil-protocol/omniscient-cti) — the 359-feed OPML this stack consumes
- [`veil-protocol/safebreach-attacks`](https://github.com/veil-protocol/safebreach-attacks) (private) — purple-team custom attacks

---

## Methodology lineage

The OMNISCIENT BLUF dossier format (28 sections, PIR weighting, KAC/ACH/I&W matrix, ICD-203 probability language, Admiralty A1-D3 source ratings) is derived from US Intelligence Community analytic tradecraft standards adapted for cyber threat intelligence at operator tempo. The scoring engine, integration pipeline, and Obsidian-vault structuring approach are original contributions.

---

## Contributing

PRs welcome for:
- New feeds (PR against [`omniscient-cti`](https://github.com/veil-protocol/omniscient-cti) instead)
- Scoring rule improvements (especially sector-specific keyword presets)
- New artifact-type templates
- AI-CLI runbook examples for additional CLIs
- Worked-example synthetic cycles for additional sectors (currently FS-flavored; healthcare / defense / tech variants welcome)

See `CONTRIBUTING.md` for PR conventions (frontmatter v1.1 compliance, scrub requirements, etc.).

---

## License

MIT — see [LICENSE](LICENSE). Originating OPML (in [`omniscient-cti`](https://github.com/veil-protocol/omniscient-cti)) is public domain.
