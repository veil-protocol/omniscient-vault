# OMNISCIENT Vault Template

> An opinionated Obsidian vault scaffold for cyber-threat-intelligence (CTI) teams
> running a bi-cycle (AM / PM) dossier cadence with a dataview-driven cockpit,
> threat-actor library, and campaign tracker.
>
> **MIT licensed. Bring your own data.**

---

## What this is

This directory is a **complete, empty Obsidian vault**. Open it with the
Obsidian desktop app, point at this `vault-template/` directory, install the
required plugins (below), and you have an opinionated CTI workspace ready to
ingest its first cycle.

It is the public, employer-free, fully-genericised distillation of an
internally-run CTI knowledge base that has been refined across several months of
real cycles. Every artifact type, frontmatter field, dataview query, and folder
purpose in this scaffold represents a workflow decision that has paid for itself
under production load.

This scaffold ships with:

- A **cockpit** (`00-Cockpit/`) — three dataview-driven dashboards that you
  open every morning and never have to manually edit
- An **advisory ingestion** lane (`01-Advisory-Ingestion/`) — one note per
  external advisory, frontmatter-graded by Admiralty source-reliability scale
- A **briefing** lane (`02-Briefings/`) with **cycle-delta briefs** between
  full dossiers
- A **campaign tracker** (`03-Campaigns/`) for adversary activity sustained
  across multiple cycles
- A **library** (`04-Library/`) split into per-actor, per-malware, and
  per-technique profiles
- A set of **trackers** (`05-Trackers/`) — carry-overs, CVE priority,
  actor tempo, and a critical THREATCON log
- A **strategic memos** lane (`06-Strategic-Memos/`) for longer-form analytic
  products
- A **template library** (`99-Templates/`) — one template per artifact type,
  with frontmatter v1.1 schema baked in

A fully synthetic worked example lives in the sibling directory
`../examples/EXAMPLE-CYCLE-2099-12-31/`. Read it second, after this README.

---

## Required Obsidian plugins

This vault depends on two community plugins. Without them, the dashboards will
render as raw code blocks and the templates will not auto-fill.

| Plugin | Required? | Purpose |
|---|---|---|
| **Dataview** | YES | Powers every dashboard, tracker, and README aggregation. The cockpit is unusable without it. |
| **Templater** | YES | Auto-fills date, cycle, and ID fields when you create a new artifact from a template. |
| **Excalidraw** | optional | Useful for attack-path diagrams in strategic memos. |
| **Tasks** | optional | If you prefer task-style action tracking over dataview tables. |

A minimal `community-plugins.json` is shipped in `.obsidian/` declaring these
two as required. After enabling them in Obsidian, point Templater at
`99-Templates/` (Settings → Templater → Template folder location).

---

## Folder-by-folder tour

### `00-Cockpit/` — the dashboards you open every morning

Three notes:

- **`INDEX.md`** — vault home. Dataview-only. Shows: most recent dossier,
  open carry-overs, open action items, recent cycle-delta briefs, active
  campaign count by tier, threat-actor count by tier, last 7 days of advisory
  ingestion.
- **`ACTIVE-CYCLE.md`** — current cycle dashboard. Shows: THREATCON composite,
  today's P1 list, current standing watches with day countdown, KAC (key
  assumption challenge) status table.
- **`OPEN-ACTIONS.md`** — action items dashboard. Grouped by priority, with
  due-this-week section and a PERSISTING (>7 days old) callout.

**You never hand-edit these files.** They are dataview queries. They reflect
whatever is in the rest of the vault.

### `01-Advisory-Ingestion/` — one note per external advisory

Drop a note here every time a CERT, vendor, or open-source feed publishes
something worth grading. Use the `advisory-ingestion-template.md` from
`99-Templates/`. Required frontmatter: `cti_id`, `ingest_date`,
`grade` (Admiralty A1–D4), `relevance` (tier-1 through tier-4), `linked_actors`,
`linked_techniques`. The cockpit shows the last 7 days here automatically.

### `02-Briefings/` — dossiers and cycle-delta briefs

Full dossiers (the 28-section format — see `99-Templates/dossier-template.md`)
live at the top of this folder. Inter-cycle deltas live in
`02-Briefings/cycle-deltas/`. Cycle-delta briefs are short (~1 page) and capture
only what changed since the prior full dossier.

### `03-Campaigns/` — adversary activity sustained across cycles

A pattern is promoted to a campaign card when it sustains across **two or more
cycles** with corroborating evidence. Each card has a `campaign_id`, `tier`
(tier-1 most-critical through tier-4 monitor), `primary_actor`,
`first_observed`, `last_observed`, and a `linked_techniques` array.

### `04-Library/` — durable per-entity reference cards

Three sub-libraries:

- `threat-actors/` — per-actor profile, one note per actor. Tier, aliases,
  motivation, TTPs, recent campaigns.
- `malware/` — per-family profile. Family aliases, detection signatures,
  C2 patterns, known operators.
- `techniques/` — per-TTP analytic notes (typically anchored to a MITRE
  ATT&CK technique ID).

### `05-Trackers/` — the persistence layer

- `carry-over-master-tracker.md` — every open carry-over with status, owner,
  cycle-count (how many cycles it has persisted).
- `cve-priority-tracker.md` — CVEs with KEV / EPSS / vendor-confirmed-exploit
  status and your team's prioritisation tier.
- `actor-tempo-tracker.md` — per-actor mention count per month. Create a new
  copy each month.
- `CRITICAL-THREATCON-LOG.md` — append-only log of every THREATCON
  CRITICAL declaration with timestamp, trigger, and resolution.

### `06-Strategic-Memos/` — longer-form analytic products

For analyses that span more than one cycle. Use the
`strategic-memo-SEED-template.md` to start — the SEED format forces a
falsifiable thesis and an invalidation indicator before you write the body.

### `99-Templates/` — single source of truth for artifact shape

Every artifact in this vault must be created from one of these templates. The
frontmatter is non-negotiable: it is what the cockpit dataview queries depend on.

---

## Frontmatter convention (v1.1)

Every artifact has:

```yaml
tags: [<type-emoji>]      # one emoji per type — drives dataview type filters
aliases: []                # search-friendly alternate names
date_created: YYYY-MM-DD
last_updated: YYYY-MM-DD
template_version: 1.1
quality: A+|A|B|C|broken   # audit grade
validation_status: validated|documented-only|hypothesis|operator-blocked|draft|template-only|archived
```

Per-type required fields are documented in each template's frontmatter block.
The full per-type schema is also documented inline in each template file (see
`99-Templates/*.md`).

---

## How agents (or analysts) populate this vault

Four common workflows:

**1. New advisory arrives.**
Open `99-Templates/advisory-ingestion-template.md`, save a new copy in
`01-Advisory-Ingestion/`, fill in the frontmatter (grade, relevance,
linked actors), summarise in ≤4 sentences, and link any related techniques
or actors using `[[wiki-style]]` links. The cockpit picks it up on next open.

**2. Cycle boundary (AM or PM).**
If it is a full-dossier cycle, copy `99-Templates/dossier-template.md` into
`02-Briefings/` with the date-stamped filename. If it is a between-cycle delta,
copy `99-Templates/cycle-delta-brief-template.md` into
`02-Briefings/cycle-deltas/`. Dataview will surface it.

**3. Pattern sustains across cycles.**
Promote it to a campaign by copying
`99-Templates/campaign-card-template.md` into `03-Campaigns/`. Backfill
`first_observed` from the earliest dossier that referenced the pattern. Link the
contributing advisory and dossier notes.

**4. Insight needs longer-form treatment.**
Open `99-Templates/strategic-memo-SEED-template.md`, write the thesis sentence
and the falsification indicator first, save into `06-Strategic-Memos/`, then
draft.

---

## License

MIT. See `LICENSE` in the repo root. Templates and dataview queries are free to
copy, fork, and adapt.

---

## Coordinating with `methodology/FRONTMATTER-SCHEMA.md`

The repo-level methodology folder (`../methodology/`) is the **specification**.
This vault template is the **reference implementation** of that specification.
If frontmatter conventions change, update the spec first, then propagate to
templates here, then bump `template_version` on each affected template.

---

## Next steps

1. Install Obsidian.
2. Open this `vault-template/` directory as a vault.
3. Enable Dataview and Templater.
4. Point Templater at `99-Templates/`.
5. Open `00-Cockpit/INDEX.md` — confirm dataview blocks render.
6. Read `../examples/EXAMPLE-CYCLE-2099-12-31/README.md` for a worked example.
7. Delete the example directory before going live with real data.
