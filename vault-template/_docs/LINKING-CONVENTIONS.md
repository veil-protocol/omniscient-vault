<!--
SPDX-License-Identifier: MIT
Copyright (c) 2099 Omniscient Vault contributors
Licensed under the MIT License. See LICENSE in the repo root.
-->

# Linking Conventions

How notes connect in the Omniscient Vault — wikilinks, aliases, transclusion, MOCs, block references, and the link mesh that makes the cockpit + Library + cycle artifacts navigate as one knowledge graph.

Cross-references: [VAULT-STRUCTURE-RATIONALE](./VAULT-STRUCTURE-RATIONALE.md) · [DATAVIEW-COOKBOOK](./DATAVIEW-COOKBOOK.md) · [DAILY-DRIVER-WORKFLOW](./DAILY-DRIVER-WORKFLOW.md)

---

## Wikilink syntax

Obsidian wikilinks resolve to a target file by name (or alias). Five forms cover 99% of usage.

| Form | Example | Renders as | When to use |
|---|---|---|---|
| Bare | `[[apt-acme]]` | apt-acme | Targeting a note by filename |
| Alias / display | `[[apt-acme\|APT Acme]]` | APT Acme | When the filename is ugly but the displayed text should read naturally |
| Section | `[[apt-acme#Tooling]]` | apt-acme > Tooling | Pointing at a specific H1/H2/H3 heading |
| Section + display | `[[apt-acme#Tooling\|APT Acme tooling]]` | APT Acme tooling | Most readable form when both display and target need control |
| Block reference | `[[apt-acme#^ttp-7]]` | apt-acme > ^ttp-7 | Pointing at a specific paragraph or list item |

Block references use a caret + arbitrary ID: `Adversary registers Acme-Corp lookalike domains. ^ttp-7`. Once the marker exists, any other note can cite that exact paragraph with `[[apt-acme#^ttp-7]]`.

---

## Aliases

Frontmatter aliases let one note answer to multiple names. Define them in the actor / malware / campaign templates:

```yaml
---
title: "APT Acme"
aliases: [APT-Acme, Acme, AcmeBear, TA-99]
---
```

Now `[[APT-Acme]]`, `[[Acme]]`, `[[AcmeBear]]`, and `[[TA-99]]` all resolve to the same file. Aliases are case-insensitive and tolerate punctuation variants.

**Discipline**: alias every cluster identifier your industry uses (CrowdStrike's BEAR name, Mandiant's APT number, Microsoft's element name, Secureworks' threat group). Aliasing once means the rest of the vault can use whichever name was natural at writing time.

---

## Embedded / transcluded notes

`![[target]]` embeds the target's rendered content inline. Use cases:

- **Dossier → campaign card**: embed a campaign card's "Key Findings" block at the top of a cycle delta so the operator does not need to click through.
  ```
  ## Active campaigns this cycle
  ![[CAMP-2099-001#Key Findings]]
  ![[CAMP-2099-002#Key Findings]]
  ```
- **Cockpit → tracker chart**: embed a Dataview-generated table from a tracker file into the cockpit.
- **Strategic memo → KAC entry**: embed the source KAC line item directly into the memo's "Origin" section so the reader sees the analytic-confidence assessment without leaving the memo.

Embedded blocks update live — if the source changes, the embed reflects it on next render.

**Gotcha**: deep recursive embeds (A embeds B which embeds C which embeds A) will loop. Obsidian guards against the infinite case but the output is unpredictable. Keep embed depth at 1.

---

## Outgoing links pane

`View → Outgoing links` (or the right-sidebar icon) shows every wikilink the current note emits. Use it to verify a cycle delta references all the expected artifacts: did the briefing actually link the advisory notes? The library entries? The promoted campaign?

This pane is your first-pass quality check during cycle review.

---

## Backlinks pane

`View → Backlinks` shows every note that links **to** the current file. This is how you answer "who depends on this?" — if you are about to rename `apt-acme.md`, the backlinks pane tells you what will break.

Backlinks also reveal **unlinked mentions**: notes that mention the current filename or an alias in prose but did not use wikilink syntax. Convert these to proper links one at a time — it materially improves graph density.

---

## Graph view

`View → Open graph view` opens the link mesh as a force-directed graph. Default rendering is overwhelming on vaults > 500 notes. Useful filter recipes:

- **Active cycle only**: filter `path:02-Briefings/cycle-deltas/2099-12` to see just December's cycles and their out-links.
- **Single actor cluster**: filter `tag:#actor/apt-acme` to see APT Acme's profile + every artifact tagged with that actor.
- **Campaign mesh**: filter `path:03-Campaigns/active` to see every active campaign and its inter-campaign references.

Save filter presets via the gear icon. The local graph (`Cmd+P → Graph view: Open local graph`) is more useful day-to-day — it shows the neighborhood of just the current note, two hops out.

---

## Tags vs links

Both exist in Obsidian; they answer different questions.

| | Tag (`#actor/apt-acme`) | Wikilink (`[[apt-acme]]`) |
|---|---|---|
| **Renders as** | Inline chip, filter-able | Navigable hyperlink |
| **Backlinks pane** | No | Yes |
| **Graph view** | Optional | Always |
| **Search facet** | Yes | No |
| **Use for** | Faceting search ("show me everything tagged APT Acme") | Stating a relationship ("this advisory is attributed to APT Acme") |
| **Lifetime** | Transient — can be retagged en masse | Durable — represents a knowledge-graph edge |

Rule of thumb: if removing the connection would lose information, use a wikilink. If you would happily lose the connection in a future refactor, use a tag.

The shipped templates use **both**: `tags: [actor/apt-acme]` for search facets AND `[[apt-acme]]` in the prose for navigation. Don't choose one — use them together.

---

## Block references for citation

When a memo cites a specific finding from a dossier, mark the source paragraph with a block ID and cite it precisely:

In `2099-12-31-cycle-vault-delta-am.md`:
> Acme-Corp lookalike domains registered via Namecheap reseller ID 99887. ^finding-acme-domains

In `06-Strategic-Memos/AI-042-seed.md`:
> Per cycle delta finding: ![[2099-12-31-cycle-vault-delta-am#^finding-acme-domains]]

This gives you tight, audit-grade traceability — the memo embeds the exact source paragraph, not a paraphrase. Block IDs survive note rename (they are stored in the source file, not the link).

---

## MOCs — Maps of Content

A MOC is a note whose primary job is to aggregate links to other notes. The Omniscient Vault has three first-class MOCs:

- `00-Cockpit/INDEX.md` — vault-wide MOC linking to every work-stream folder + key reports
- `00-Cockpit/ACTIVE-CYCLE.md` — MOC for the currently-active cycle's artifacts
- `04-Library/README.md` — MOC indexing actors / malware / TTPs

MOCs combine **static curated wikilinks** ("here are the canonical entry points") with **Dataview queries** ("here are the latest 10 cycle deltas, auto-updating"). Templates for new MOCs live in `99-Templates/moc-template.md`.

When to create a new MOC: if you find yourself searching for the same set of 5+ notes more than twice a week, that set deserves a MOC.

---

## Folder notes pattern

Obsidian does not have a built-in "folder homepage" concept. The convention: put a `README.md` inside each folder, structured as that folder's MOC. The vault ships per-folder `README.md` files explaining the folder's purpose + a Dataview query listing its contents.

Operators tend to ignore folder READMEs unless they have a habit of opening them. The "Quick Switcher++" plugin (see [OBSIDIAN-PLUGIN-GUIDE](./OBSIDIAN-PLUGIN-GUIDE.md#quick-switcher-darlalobsidian-switcher-plus)) supports a "directory" mode that surfaces READMEs prominently — recommend enabling it.

---

## Cross-cycle linking

Each cycle delta should link back to the **previous cycle's** delta in its frontmatter:

```yaml
---
cycle: 2099-12-31-am
previous_cycle: "[[2099-12-30-cycle-vault-delta-pm]]"
next_cycle: "[[2099-12-31-cycle-vault-delta-pm]]"  # filled in by next cycle's author
---
```

This creates a chronological doubly-linked list traversable from any cycle. Combined with the Calendar plugin (see [OBSIDIAN-PLUGIN-GUIDE § Calendar](./OBSIDIAN-PLUGIN-GUIDE.md#calendar-liamcainobsidian-calendar-plugin)) you can jump backward N cycles deterministically.

Also link from the cycle delta to:
- Every advisory-ingestion note authored in this cycle window
- Every campaign card touched (new, reinforced, archived)
- Every library entry created or substantially updated
- Every KAC tracker entry promoted to a strategic memo SEED

The advisory-ingestion notes link back to their parent cycle (`parent_cycle: "[[2099-12-31-cycle-vault-delta-am]]"` in frontmatter), closing the loop.

---

## Library cross-references

Library entries form a dense sub-graph:

- **Actor profile** links to → malware families used, TTPs employed, campaigns attributed, recent advisories referencing the actor
- **Malware family** links to → actors known to use it, campaigns featuring it, references explaining it
- **TTP note** links to → actors using the TTP, malware implementing it, detection guidance

Library cross-references are the highest-value links in the vault because they accumulate. After 6 months of cycles, an actor profile that started with 3 links has 80+ — that profile becomes a one-page summary of everything the vault knows about the adversary, all reachable in one click.

---

## Avoiding link rot

Renames break links unless you do one of three things:

1. **Use Obsidian's "Rename file" command** (`F2` on the note). Obsidian rewrites every wikilink in the vault automatically. Always use this — never rename via the OS file manager.
2. **Add an alias before deleting an old name**. If you rename `apt-acme.md` to `apt-acme-bear.md`, add `aliases: [apt-acme]` so old links still resolve.
3. **Leave a redirect stub**. For high-traffic notes, leave the old filename as a one-line stub: `Moved to [[apt-acme-bear]].` Obsidian will follow the redirect on click.

Combine all three for actor / malware renames — they are the most-linked notes in the vault.

Periodically run `Cmd+P → Dataview: Drop and rebuild index` then check the Outgoing Links pane on key MOCs for unresolved (red) wikilinks. Fix immediately.

---

## Worked example: the link chain

Trace a single intelligence finding through the vault:

```mermaid
flowchart LR
    A[00-Cockpit/INDEX.md] -->|MOC link| B[02-Briefings/cycle-deltas/<br/>2099-12-31-am.md]
    B -->|wikilink| C[01-Advisory-Ingestion/<br/>2099-12-31-acme-lookalike-domains.md]
    C -->|wikilink| D[03-Campaigns/active/<br/>CAMP-2099-001.md]
    D -->|wikilink| E[04-Library/threat-actors/<br/>apt-acme.md]
    E -->|wikilink| F[04-Library/malware-families/<br/>acmestealer.md]
    E -->|wikilink| G[04-Library/ttps/<br/>T1583.001-domain-registration.md]
    D -->|block ref| H[05-Trackers/KAC-tracker.md#^KA-EXAMPLE-1]
    H -->|wikilink| I[06-Strategic-Memos/AI-042-seed.md]
    I -->|block embed| C
```

Reading the chain: the cockpit links to today's AM cycle, which references an advisory-ingestion note for newly-registered Acme-Corp lookalike domains, which is promoted into a tracked campaign attributed to APT Acme, whose actor profile links the malware family AcmeStealer and the relevant MITRE technique. The campaign references a key analytic claim (KA-EXAMPLE-1) tracked in the KAC tracker, which seeded a strategic memo (AI-042). The strategic memo, in turn, embeds the original source advisory paragraph as proof. Every hop is one keystroke. The cockpit + Dataview surface the whole chain when you ask "what is this cycle's chain of evidence?"

---

## Link mesh density (a target)

A healthy vault has a link mesh roughly 3-7x denser than its file count. After 50 cycles you might have ~800 files and ~3000-5000 wikilinks. If your link count is much lower, you are under-linking — the graph view will look like islands and search will dominate over navigation. If it is much higher, you may be over-linking trivia (every mention of "Windows" wikilinking to a Windows note) and degrading signal-to-noise.

The Dataview cookbook ([§ pattern 20 — broken-wikilink checker](./DATAVIEW-COOKBOOK.md)) includes a query to find unresolved wikilinks; run it weekly.
