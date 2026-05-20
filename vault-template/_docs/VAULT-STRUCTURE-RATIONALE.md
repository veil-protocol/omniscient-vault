<!--
SPDX-License-Identifier: MIT
Copyright (c) 2099 Omniscient Vault contributors
Licensed under the MIT License. See LICENSE in the repo root.
-->

# Vault Structure Rationale

Why the folders look the way they do, why the prefixes matter, and which anti-patterns will silently rot the cockpit. Read this before reorganizing anything.

Cross-references: [OBSIDIAN-PLUGIN-GUIDE](./OBSIDIAN-PLUGIN-GUIDE.md) · [LINKING-CONVENTIONS](./LINKING-CONVENTIONS.md) · [DAILY-DRIVER-WORKFLOW](./DAILY-DRIVER-WORKFLOW.md)

---

## The map

```mermaid
flowchart TD
    A[vault-template/]
    A --> C0[00-Cockpit/<br/>entry point · always sorts first]
    A --> C1[01-Advisory-Ingestion/<br/>one note per P1 advisory]
    A --> C2[02-Briefings/<br/>cycle deltas · executive briefings]
    A --> C3[03-Campaigns/<br/>campaign cards · chain diagrams]
    A --> C4[04-Library/<br/>actors · malware · TTPs · references]
    A --> C5[05-Trackers/<br/>KAC · CVE · actor tempo · watch list]
    A --> C6[06-Strategic-Memos/<br/>SEED memos · finished memos]
    A --> C99[99-Templates/<br/>Templater target · always sorts last]
    A --> CD[_docs/<br/>operator documentation · this folder]

    C0 --> C0a[INDEX.md · MOC]
    C0 --> C0b[ACTIVE-CYCLE.md]
    C0 --> C0c[OPEN-ACTIONS.md]
    C2 --> C2a[cycle-deltas/]
    C2 --> C2b[executive-briefings/]
    C3 --> C3a[active/]
    C3 --> C3b[archived/]
    C4 --> C4a[threat-actors/]
    C4 --> C4b[malware-families/]
    C4 --> C4c[ttps/]
    C4 --> C4d[references/]
    C5 --> C5a[KAC-tracker.md]
    C5 --> C5b[CVE-tracker.md]
    C5 --> C5c[actor-tempo.md]
    C5 --> C5d[watch-list.md]
```

---

## Why six work-stream folders (not artifact-type folders)

The vault is organized by **what the operator is doing**, not by what an artifact looks like. This is the core decision and everything else follows from it.

A traditional "organize by artifact type" layout would look like `notes/`, `briefings/`, `diagrams/`, `references/`. That is the obvious default and it is wrong for an operator-tempo intelligence pipeline. After three weeks of cycles you end up with 200+ notes in `briefings/` and nothing tells you which ones are this week's vs three months stale, which ones feed which campaign, or which ones are blocked on action items. Search starts to dominate over navigation. The cockpit becomes a chronological dump.

A work-stream layout makes the question "what am I about to do?" map cleanly to a single folder. Authoring a cycle delta: `02-Briefings/cycle-deltas/`. Logging a new P1 advisory: `01-Advisory-Ingestion/`. Promoting an emerging threat into a tracked campaign: `03-Campaigns/active/`. Filing an actor profile for the first time: `04-Library/threat-actors/`. The folder tells you the workflow; the cockpit Dataview queries do the cross-cutting aggregation.

This is the same principle that lean project-aligned repositories use: keep top-level folders few, scoped, and aligned with how work actually flows. Archive what is not being used so the active surface stays small. The vault ships with six work-stream folders because that is the smallest set that covers the daily intelligence cycle without overlap. Adding a seventh ("indicators/", "campaigns-by-sector/", etc.) tends to introduce ambiguity — where does this note go? — and ambiguity is the enemy of an operator-tempo workflow.

---

## The `00-` and `99-` prefix convention

Obsidian's file explorer sorts alphanumerically. Prefixing with `00-`, `01-`, `02-`... gives you deterministic ordering and an obvious entry point.

- `00-Cockpit/` always sorts first because it is where every session begins. Open Obsidian, glance at the cockpit, decide what to do next.
- `99-Templates/` always sorts last because operators should rarely open it directly — Templater fires templates automatically based on folder rules. Putting templates at the bottom keeps them out of the way.
- `_docs/` uses an underscore prefix instead of a number. Underscore sorts before digits in most file systems but after digits in Obsidian's default sort (which is locale-aware case-insensitive). In practice the underscore prefix excludes the folder from "active cycle work" mental model — it is a reference folder, not a workspace.

The numbered work-stream folders (01 through 06) follow the **causal order of a cycle**: ingest advisories → write the briefing → update campaigns → file library entries → maintain trackers → draft strategic memos. The numbering is not a strict order-of-operations (an operator may file a library entry before writing the briefing) but it matches the dominant flow.

---

## Why `99-Templates/`

Templater convention is "templates folder is whatever you point it at." Several public Obsidian setups use `_templates/`, `templates/`, or `.templates/`. The Omniscient Vault picks `99-Templates/` for two reasons:

1. **Always-last sort** — operators see it at the bottom of the explorer, signaling "infrastructure, not workspace."
2. **Visible by default** — `.templates/` is hidden on macOS and confuses new operators. `_templates/` sorts before workspace folders in some locales. `99-` is unambiguous.

If you import a template pack from another community vault, drop it inside `99-Templates/` and re-point Templater. Do not create a second template folder.

---

## Why `00-Cockpit/`

The cockpit is the **default landing page**. When an operator opens the vault, the cockpit's three pages (`INDEX.md`, `ACTIVE-CYCLE.md`, `OPEN-ACTIONS.md`) answer:

- What is the current state of the intelligence pipeline?
- What artifacts are in flight for the active cycle?
- What action items am I behind on?

Pure Dataview. No hand-maintained content. If a cockpit page ever requires manual editing, the design has drifted — file an issue and fix the query.

The `00-` prefix guarantees the cockpit is the first thing the operator sees. Combined with Obsidian's "open last file" setting (recommend turning OFF so you always land on the cockpit), this enforces a "start your session by orienting" habit.

---

## Why `_docs/`

This documentation folder uses an underscore prefix to communicate "reference material, not a workspace." Operators do not author into `_docs/` during a cycle; they read from it when stuck.

Underscore-prefix folders are also conventionally excluded from cycle-authorship automation. If you build a Templater script that loops over "active" folders, exclude any folder whose name starts with `_` or `.`.

---

## Naming conventions

### Files

- **kebab-case** for the on-disk filename: `apt-acme-actor-profile.md`, not `APT_Acme_Actor_Profile.md` or `apt acme actor profile.md`. Spaces break URL anchors and complicate git diff readability.
- **frontmatter `title:`** for the human display name: `title: "APT Acme — Actor Profile"`. Obsidian's `Settings → Files & Links → Show full path in title bar` plus a friendly `title` frontmatter gives you both a clean URL and a readable header.
- **aliases** for shortcuts: `aliases: [APT-Acme, Acme]` lets `[[APT-Acme]]` resolve correctly without typing the full filename.

### Dates

- **Cycle artifacts**: `YYYY-MM-DD-{slug}.md` — e.g., `2099-12-31-cycle-vault-delta-am.md`. The date prefix sorts chronologically and matches Periodic Notes conventions.
- **Library entries**: semantic naming — `apt-acme.md`, `cve-2099-99999.md`, `malware-acmestealer.md`. Library entries are stable references, not cycle artifacts; date-prefixing them would create artificial churn.
- **Campaign cards**: `CAMP-YYYY-NNN.md` where NNN is a zero-padded sequence number per year. Reset NNN on Jan 1.
- **Strategic-memo SEEDs**: `AI-NNN-seed.md` where AI-NNN is the originating action-item ID from `05-Trackers/KAC-tracker.md`.

### Frontmatter

Every artifact has frontmatter. The required-field set is documented in `methodology/FRONTMATTER-SCHEMA.md` (frontmatter v1.1). The Linter plugin (see [OBSIDIAN-PLUGIN-GUIDE § Linter](./OBSIDIAN-PLUGIN-GUIDE.md#linter-platersobsidian-linter)) enforces on save. Missing fields break Dataview queries silently — the cockpit just stops counting that note.

---

## Folder size guidelines (when to split)

- **< 50 notes**: keep flat. Don't pre-optimize.
- **50–200 notes**: introduce sub-folders by date-window or topic — e.g., `04-Library/threat-actors/` splits into `04-Library/threat-actors/by-region/{cn,ru,kp,ir,other}/` once you cross 50 actor profiles.
- **> 200 notes in one folder**: Obsidian's file explorer becomes annoying. Split by year (`2099/`, `2100/`), by sector, or by actor cluster. Update Dataview queries with the new path filter.

`02-Briefings/cycle-deltas/` will outgrow 200 notes inside 6 months at standard cadence. Recommended split: `02-Briefings/cycle-deltas/YYYY/` (one sub-folder per year) starting on the first cycle of a new year. Update the cockpit queries to use `FROM "02-Briefings/cycle-deltas"` (recursive) so the split is transparent.

---

## Anti-patterns to avoid

- **Don't create a `Inbox/` folder.** New artifacts should land in their work-stream folder immediately, populated by Templater. An "inbox" becomes a graveyard.
- **Don't organize by artifact tag alone.** Tags are search facets, not file system structure. See [LINKING-CONVENTIONS § Tags vs links](./LINKING-CONVENTIONS.md#tags-vs-links).
- **Don't deeply nest** (`04-Library/threat-actors/state-sponsored/cn/apt-acme/profile.md`). Three levels is the practical maximum before navigation becomes painful.
- **Don't mix daily artifacts with reference material in the same folder.** Date-prefixed cycle notes and semantic-named library entries should never share a folder; sort order becomes incoherent.
- **Don't add custom folders without updating cockpit queries.** If you create `07-IOC-Exports/`, the cockpit will not see it. Either teach the queries about the new folder or use an existing folder.
- **Don't rename work-stream folders.** Every cockpit query, Templater folder template, and example walkthrough hardcodes the `01-Advisory-Ingestion/` path. Renaming cascades into 50+ silent breakages.
- **Don't commit `.obsidian/workspace.json`.** It contains your personal pane layout; per-machine. The vault `.gitignore` already excludes it — leave it that way.

---

## When the structure stops fitting

The vault is opinionated but not rigid. If after 90 days of operation you find yourself routinely fighting the layout — for example, you produce more campaign cards than briefings and `03-Campaigns/` has become the de facto entry point — that is a signal to rethink, not a signal to add more folders. Talk to whoever maintains your fork before reorganizing, and update the cockpit + templates + `_docs/` in the same commit so the next operator has a coherent picture.

The shipped structure is the smallest layout that has worked across multiple operators running daily cycles. Diverge deliberately.
