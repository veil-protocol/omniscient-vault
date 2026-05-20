<!--
SPDX-License-Identifier: MIT
Copyright (c) 2099 Omniscient Vault contributors
Licensed under the MIT License. See LICENSE in the repo root.
-->

# Daily Driver Workflow

How an operator actually uses the Omniscient Vault during a cycle — hotkeys, search-driven recall, workspaces, the step-by-step authoring flow, and the productivity hacks that compound over weeks.

Cross-references: [OBSIDIAN-PLUGIN-GUIDE](./OBSIDIAN-PLUGIN-GUIDE.md) · [DATAVIEW-COOKBOOK](./DATAVIEW-COOKBOOK.md) · [TEMPLATER-COOKBOOK](./TEMPLATER-COOKBOOK.md) · [CUSTOMIZATION-GUIDE](./CUSTOMIZATION-GUIDE.md)

---

## The four core verbs

Day-to-day vault usage breaks down into four verbs. Master one keystroke for each and ~80% of friction vanishes.

| Verb | Keystroke | Tool |
|---|---|---|
| **Jump** to a known note | `Cmd+O` | Quick Switcher (++ recommended) |
| **Search** the whole vault | `Cmd+Shift+F` | Built-in full-text search |
| **Command** anything | `Cmd+P` | Command palette |
| **Create** a new artifact | `Cmd+N` in target folder | File system + folder template |

These four cover navigation, recall, action, and authoring. Everything else is acceleration on top.

---

## Quick Switcher (`Cmd+O`)

The single highest-ROI keystroke. Type a few characters; Obsidian fuzzy-matches against file names + aliases.

Tips:
- Pre-pend `>` to search command palette instead.
- Pre-pend `#` to search by tag.
- Pre-pend `^` to search by block reference.
- Pre-pend `[[` to insert a wikilink at cursor instead of opening.

With Quick Switcher++ installed (see [OBSIDIAN-PLUGIN-GUIDE § Quick Switcher++](./OBSIDIAN-PLUGIN-GUIDE.md#quick-switcher-darlalobsidian-switcher-plus)), additional modes:

- `Cmd+Shift+O` → open with focus on headings within a file
- `Cmd+Option+O` → open by recent / starred / bookmarked
- `Cmd+Ctrl+O` → open the related-notes panel

Recommend training muscle memory for the bare `Cmd+O` first, then layering the `++` modes after two weeks.

---

## Command Palette (`Cmd+P`)

Every Obsidian command + every plugin command searchable by name. The 10 most-used commands during a cycle:

1. `Templater: Create new note from template`
2. `Dataview: Drop and rebuild index`
3. `Tasks: Toggle task done`
4. `Excalidraw: Create new drawing`
5. `Graph view: Open local graph`
6. `Quick Switcher: Search and replace in current file`
7. `Obsidian Git: Create backup`
8. `Periodic Notes: Open today's daily note`
9. `Linter: Lint current file`
10. `Workspaces: Load workspace`

Memorize 3-5; the rest live in muscle memory of `Cmd+P` + partial name.

---

## Search (`Cmd+Shift+F`)

Vault-wide full-text search. Supports operators:

- `file:` — filter by filename substring
- `path:` — filter by folder path
- `tag:#actor/apt-acme` — filter by tag
- `line:(claim ki)` — match terms on the same line
- `block:(claim ki)` — match terms in the same block
- `/regex/` — regex search

Combine: `path:02-Briefings tag:#actor/apt-acme line:(persistence registry)` finds every cycle delta tagged APT Acme with "persistence" and "registry" on the same line. Surfaces the exact paragraphs across months of cycles in milliseconds.

**Pin the search pane**. `Cmd+Shift+F` to open, then click the pin icon. Now search results persist across pane switches — useful when triangulating across multiple notes.

---

## Tag Pane

`View → Tag Pane` (or right-sidebar icon) lists every tag in the vault with frequency counts. Click any tag to filter the search results.

Tag hierarchy matters. The vault convention:

- `actor/apt-acme`, `actor/apt-bravo` — actor cluster facet
- `malware/acmestealer` — malware family facet
- `ttp/T1059.001` — MITRE technique facet
- `sector/finance`, `sector/healthcare` — sector facet
- `priority/p1` — priority facet
- `status/open`, `status/resolved` — status facet

Hierarchical tags appear as nested branches in the tag pane. Click `actor/` to see every actor sub-tag at once.

---

## Daily Notes & Periodic Notes

With the Periodic Notes plugin (see [OBSIDIAN-PLUGIN-GUIDE § Periodic Notes](./OBSIDIAN-PLUGIN-GUIDE.md#periodic-notes-liamcainobsidian-periodic-notes)) configured to point at `02-Briefings/cycle-deltas/` with the cycle-delta template, `Cmd+P → Periodic Notes: Open today's daily note` will:

1. Check if today's cycle file exists.
2. If yes, open it.
3. If no, create it with the template fully populated.

One keystroke from "I need to start today's cycle" to "I am editing the populated dossier."

For multi-cycle days (AM + PM), use Templater's `Cmd+P → Templater: Create new note from template → cycle-delta.md`; the template prompts for AM/PM suffix.

---

## Workspaces

Obsidian Workspaces (built-in plugin — enable in `Settings → Core plugins`) save the entire pane layout: which files are open, in which split, with which sidebars visible. Save a workspace per task.

Recommended workspaces:

### "Cycle Authoring"
- Left split: `00-Cockpit/ACTIVE-CYCLE.md` (read-only reference)
- Center: today's cycle dossier
- Right split: `99-Templates/cycle-delta.md` (reference for section names)
- Left sidebar: file explorer
- Right sidebar: outgoing links + backlinks

### "Library Curation"
- Center: actor profile being enriched
- Right split: source advisory note
- Right sidebar: graph view (local, 2 hops)

### "Cockpit Review"
- 3-column split: INDEX | ACTIVE-CYCLE | OPEN-ACTIONS
- No sidebars
- Used for the 10-minute morning standup glance

Save with `Cmd+P → Workspaces: Save workspace`. Load with `Cmd+P → Workspaces: Load workspace → <name>`.

---

## Split panes

`Cmd+Click` a wikilink opens it in a split pane to the right. `Cmd+Opt+Click` opens below. Use this constantly during authoring — the dossier on the left, source advisories on the right, drag-out quotes without losing your place.

To unsplit, drag the pane's tab onto an existing pane's tab.

---

## Pinning

Click the pin icon on any pane's tab to keep that file always-visible while you switch between others. Pin the cockpit pages during cycle authoring so they never get closed accidentally.

---

## Hotkeys

Recommended remappings (configure at `Settings → Hotkeys`):

| Hotkey | Action | Why |
|---|---|---|
| `Cmd+Shift+O` | Templater: Create new note from template | One-keystroke new artifact |
| `Cmd+Shift+E` | Templater: Open insert template modal (cycle-delta) | Direct shortcut for the most-common template |
| `Cmd+L` | Insert wikilink | Faster than typing `[[` |
| `Cmd+Shift+L` | Insert embedded link `![[ ]]` | Transclusion |
| `Cmd+T` | Toggle Live Preview / Source | Frontmatter editing |
| `Cmd+G` | Open local graph | One-keystroke graph view |
| `Cmd+Shift+G` | Open full graph | Vault-wide graph |
| `Cmd+Shift+B` | Obsidian Git: Create backup | One-keystroke commit |
| `F2` | Rename file | Vault-safe rename (rewrites all wikilinks) |

Export your hotkey config with `Cmd+P → Hotkeys: Export hotkeys` and check it into the vault if multiple operators want to share bindings.

---

## The cycle authoring workflow (step-by-step)

The reference flow assuming an AI CLI is doing the heavy lifting and the operator is reviewing + curating.

### 0. Pre-cycle (90 seconds)

- Open the vault. Land on `00-Cockpit/INDEX.md` (configure Obsidian to NOT remember last file).
- Glance at the THREATCON trend (pattern 10 in [DATAVIEW-COOKBOOK](./DATAVIEW-COOKBOOK.md#10-threatcon-trend-over-last-30-days)).
- Glance at overdue action items (pattern 3).
- Decide: standard cycle or escalation cycle?

### 1. AI agent produces the dossier skeleton (5–10 minutes, async)

- AI CLI scores the feed delta, picks P1/P2/P3 advisories, drafts the 28-section BLUF dossier into a scratch path (e.g., `02-Briefings/cycle-deltas/_drafts/`).
- Operator does NOT touch the vault during this window.

### 2. Operator promotes the draft (60 seconds)

- Open the AI's draft.
- `F2` rename to canonical `YYYY-MM-DD-cycle-vault-delta-am.md`.
- Move from `_drafts/` to `02-Briefings/cycle-deltas/`.
- Verify frontmatter is intact (Linter will warn on missing fields).

### 3. AI agents populate downstream artifacts (parallel, 10–20 minutes)

- AI CLI spawns parallel sub-agents producing:
  - One advisory-ingestion note per P1 (`01-Advisory-Ingestion/`)
  - Campaign card updates (new + reinforced) (`03-Campaigns/active/`)
  - Library entries for newly-named actors / malware (`04-Library/`)
  - Tracker updates (KAC, CVE, actor tempo, watch list) (`05-Trackers/`)
  - Strategic memo SEEDs for any P0 action items (`06-Strategic-Memos/`)

### 4. Operator cockpit review (5–10 minutes)

- Open the "Cockpit Review" workspace.
- INDEX shows the new artifacts in the recent-cycles widget.
- ACTIVE-CYCLE shows everything tagged to the current cycle.
- OPEN-ACTIONS shows the new SEED items + any carry-over.
- Scan for: missing wikilinks (red text in Outgoing Links), broken frontmatter (Linter pane), action items without owners.

### 5. Operator authors the verbal briefing (10–15 minutes)

- Switch to "Cycle Authoring" workspace.
- Read the BLUF + Key Findings sections in the dossier.
- Draft the 2-3 minute verbal briefing inline at the top of `02-Briefings/executive-briefings/YYYY-MM-DD-exec-briefing.md` (new artifact via Templater).
- Verify every claim in the verbal cites a source via wikilink.

### 6. Commit + push (30 seconds)

- `Cmd+Shift+B` (mapped to Obsidian Git: Create backup) commits + pushes.
- Or run from terminal if you prefer scripted commits.

### 7. Done. Total operator time: 25–35 minutes per cycle.

If the cycle pushes past 45 minutes consistently, the bottleneck is usually:
- AI CLI is under-prompted (dossiers need too much hand-editing) → revise agent prompt
- Frontmatter is breaking Dataview (cockpit shows stale data) → run pattern 16 validator
- Too many open action items (cockpit is noisy) → escalation or closure pass

---

## Search-driven recall

"Where did I write about KA-EXAMPLE-1 corroborators?"

1. `Cmd+Shift+F` → search `KA-EXAMPLE-1 corroborator`.
2. Results pane shows every cycle note that mentioned both terms.
3. Pin the first result, open in split, paginate through the rest.

"What did I conclude about Acme Corp lookalike domains last month?"

1. `Cmd+Shift+F` → search `path:02-Briefings line:(Acme lookalike)`.
2. Filter results by date range using the pane's filter UI.

"Show me every advisory linked to APT Acme."

Two options:
- Open `04-Library/threat-actors/apt-acme.md`, glance at Backlinks pane.
- Run DATAVIEW-COOKBOOK pattern 7 filtered to APT Acme.

The vault is queryable five different ways (search, backlinks, graph, Dataview, tag pane). Use whichever surfaces the answer fastest given the question shape.

---

## Mobile review

Obsidian has iOS + Android apps. Two read-only mobile patterns:

- **Obsidian Sync** ($): official end-to-end-encrypted sync; works seamlessly across desktop + mobile. See [CUSTOMIZATION-GUIDE § sync](./CUSTOMIZATION-GUIDE.md#vault-sync-options).
- **Syncthing + Obsidian app**: peer-to-peer sync; recommended for operators who want infrastructure control. Open the synced vault folder in the Obsidian app.

Mobile is good for read + small edits (mark a task done, fix a typo). Authoring full dossiers on mobile is masochism — keep desktop primary.

---

## Productivity hacks

- **Dataview-driven daily standup**. Open `00-Cockpit/INDEX.md` at the start of each day. The cockpit IS the standup deck. No separate document.
- **Pin cockpit dashboards in a dedicated workspace** so they reload on every Obsidian launch.
- **Bind `Cmd+1` / `Cmd+2` / `Cmd+3`** to "Switch to file tab 1/2/3" so you can flip between cockpit panes without the mouse.
- **Turn off "Always update internal links"** unless you understand what it does. It can rewrite links during file moves in ways that surprise you. Use explicit `F2` renames instead.
- **Use a separate vault for personal notes**. Mixing personal task lists with operator artifacts pollutes the graph and confuses Dataview queries.
- **Run the broken-wikilink checker (pattern 20)** as part of every Friday cleanup. 15 seconds; prevents months of link rot.
- **Don't fight Obsidian's defaults until you've used the vault for a month**. Many opinionated configurations stop making sense once you have actual content; reserve customization for after the workflow has shape.
