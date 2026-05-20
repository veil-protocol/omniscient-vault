<!--
SPDX-License-Identifier: MIT
Copyright (c) 2099 Omniscient Vault contributors
Licensed under the MIT License. See LICENSE in the repo root.
-->

# Obsidian Plugin Guide

Every plugin needed to make the Omniscient Vault cockpit functional, plus strongly-recommended quality-of-life additions and an optional power-user tier. Each entry has: install steps, required settings, what it enables, and gotchas.

Cross-references: [VAULT-STRUCTURE-RATIONALE](./VAULT-STRUCTURE-RATIONALE.md) · [DATAVIEW-COOKBOOK](./DATAVIEW-COOKBOOK.md) · [TEMPLATER-COOKBOOK](./TEMPLATER-COOKBOOK.md) · [CUSTOMIZATION-GUIDE](./CUSTOMIZATION-GUIDE.md)

---

## Install flow (one-time setup)

1. Open the vault: `File → Open Vault → select vault-template/`.
2. `Settings → Community plugins → Turn on community plugins` (Obsidian shows a one-time safety prompt; accept).
3. `Settings → Community plugins → Browse` opens the catalog. Search each plugin by ID below, click Install, then Enable.
4. After enabling, open `Settings → <Plugin Name>` to apply the required configuration noted below.
5. Restart Obsidian once after the essential tier is installed to flush plugin load order.

If you prefer scripted installs, drop the plugin folders directly into `vault-template/.obsidian/plugins/<plugin-id>/` and run `Settings → Community plugins → Reload plugins`.

---

## Tier 1 — Essential (cockpit will not work without these)

### Dataview (`blacksmithgu/obsidian-dataview`)

**What it enables**: every cockpit dashboard, every tracker aggregation, every cross-cycle metric. The three cockpit pages (`00-Cockpit/INDEX.md`, `ACTIVE-CYCLE.md`, `OPEN-ACTIONS.md`) are pure Dataview queries reading frontmatter from artifact notes.

**Install**: Community plugins → search "Dataview" by blacksmithgu → Install → Enable.

**Required settings** (`Settings → Dataview`):
- **Enable JavaScript Queries**: ON. A handful of cookbook patterns (cycle-streak counter, frontmatter validator) need DQL's JS escape hatch.
- **Enable Inline Queries**: ON. Lets you embed `= dv.pages(...).length` inside prose for living counters.
- **Enable Inline JavaScript Queries**: ON.
- **Render null as**: leave default (`-`). Null markers make missing frontmatter obvious in tables.
- **Refresh Interval**: 2500 ms is fine; bump to 5000 ms on vaults > 5k notes if the cockpit feels sluggish.

**Gotchas**:
- Dataview indexes frontmatter on file save. If a query shows stale data, switch focus into the source file, re-save (Cmd+S), then return to the dashboard.
- Dataview field names are case-insensitive and dash-insensitive: `last_validated_date`, `Last Validated Date`, and `last-validated-date` all resolve to the same field. Pick one style in templates (the vault uses snake_case) and stay consistent.
- JS queries run in Obsidian's renderer context — they have full DOM access, so only enable them if you trust the vault contents. The shipped cookbook patterns are all read-only.

### Templater (`SilentVoid13/Templater`)

**What it enables**: every template under `99-Templates/` becomes a one-keystroke artifact creator. Frontmatter auto-fills `date_created`, cycle slug, sequential IDs, etc. Without Templater, you would hand-type frontmatter and inevitably break Dataview queries.

**Install**: Community plugins → search "Templater" → Install → Enable.

**Required settings** (`Settings → Templater`):
- **Template Folder Location**: `99-Templates`
- **Trigger Templater on new file creation**: ON. This is what makes folder templates work.
- **Folder Templates**: add one row per work-stream folder so new files inside that folder auto-populate from the matching template. Suggested mapping:
  - `01-Advisory-Ingestion` → `99-Templates/advisory-ingestion.md`
  - `02-Briefings/cycle-deltas` → `99-Templates/cycle-delta.md`
  - `03-Campaigns` → `99-Templates/campaign-card.md`
  - `04-Library/threat-actors` → `99-Templates/actor-profile.md`
  - `04-Library/malware-families` → `99-Templates/malware-family.md`
  - `05-Trackers` → `99-Templates/tracker-entry.md`
  - `06-Strategic-Memos` → `99-Templates/strategic-memo-seed.md`
- **Enable User System Command Functions**: only if you intend to script shell calls from templates (most operators do not need this).

**Gotchas**:
- Folder templates only fire on `File → New note` / `Cmd+N`, not on right-click → "New note from template". Train muscle memory accordingly.
- Templater syntax `<% ... %>` is evaluated once on creation. To embed live data, use Dataview inline queries instead.

### Editor (built-in)

Not a community plugin — but the workflow assumes you have both **Live Preview** (rendered + edit blended) and **Source mode** (raw markdown). Toggle with `Cmd+E`. Switch to source mode whenever you edit frontmatter or paste complex Dataview blocks; Live Preview occasionally swallows backticks.

---

## Tier 2 — Strongly recommended (vault is dramatically more useful with these)

### Excalidraw (`zsviczian/obsidian-excalidraw-plugin`)

**Enables**: campaign-chain diagrams (initial-access → execution → persistence → exfil), kill-chain visualizations, actor-cluster maps. Diagrams live as `.excalidraw.md` files and embed cleanly inside campaign cards via `![[CAMP-2099-001-chain.excalidraw]]`.

**Install**: search "Excalidraw" → Install → Enable.

**Settings worth flipping**:
- **Excalidraw filename**: `${date}-${time}` to avoid name collisions.
- **Folder for new drawings**: `03-Campaigns/_diagrams` (create it).
- **Auto-export PNG / SVG on save**: ON. Lets you reference the rendered image in `06-Strategic-Memos` where Excalidraw embeds may not render.

### Tasks (`obsidian-tasks-group/obsidian-tasks`)

**Enables**: cross-vault action-item querying. The cockpit's `OPEN-ACTIONS.md` page combines Dataview frontmatter queries with the Tasks plugin's checkbox-aware filters (overdue, due this week, scheduled).

**Install**: search "Tasks" → Install → Enable.

**Settings**:
- **Global filter**: leave blank so all `- [ ]` checkboxes are tracked.
- **Set due dates**: enable the date picker for `Cmd+P → Tasks: Edit task`.

### Calendar (`liamcain/obsidian-calendar-plugin`)

**Enables**: visual cycle navigation. Each daily cycle has a `YYYY-MM-DD-{cycle-slug}.md` artifact; the calendar makes "show me last Tuesday's PM cycle" a one-click operation.

### Periodic Notes (`liamcain/obsidian-periodic-notes`)

**Enables**: daily / weekly / monthly cycle notes with template-bound creation. Pair with Templater folder templates so `Cmd+P → Periodic Notes: Open today's daily note` opens a fully populated dossier skeleton.

**Settings**:
- **Daily Notes Format**: `YYYY-MM-DD-cycle`
- **Daily Notes Folder**: `02-Briefings/cycle-deltas`
- **Daily Notes Template**: `99-Templates/cycle-delta.md`

### Style Settings (`mgmeyers/obsidian-style-settings`)

**Enables**: live CSS variable tweaking without restarting Obsidian. Required if you use the recommended themes (Minimal, Catppuccin) since they expose dozens of configuration knobs.

### Quick Switcher++ (`darlal/obsidian-switcher-plus`)

**Enables**: fuzzy navigation across notes, headings, symbols, and bookmarks in one keystroke (`Cmd+O` remapped). Massive QoL upgrade over the built-in switcher when the vault grows past a few hundred notes.

---

## Tier 3 — Optional (install if the use-case matches your workflow)

### Iconize (`FlorianWoelki/obsidian-iconize`)

**Enables**: icons on folders and files in the explorer. Recommended for the cockpit: a shield icon on `00-Cockpit/`, an inbox icon on `01-Advisory-Ingestion/`, a chart icon on `05-Trackers/`. Pure visual polish but improves at-a-glance orientation.

### Outliner (`vslinko/obsidian-outliner`)

**Enables**: power-user bullet-list editing (Cmd+Shift+Up/Down to move list items, Tab/Shift+Tab to nest). Useful when authoring the KAC/ACH/I&W matrix inside a BLUF dossier.

### Footnote Shortcut

**Enables**: one-keystroke footnote insertion with auto-numbering. Source citations in dossiers benefit substantially.

### Image Toolkit

**Enables**: in-place screenshot annotation. Useful for marking up IOC screenshots before embedding them in an advisory-ingestion note.

### Advanced Tables (`tgrosinger/advanced-tables-obsidian`)

**Enables**: real table editing (Tab to next cell, column alignment, sort by column). Trackers heavy with tabular data become editable without raw-markdown pain.

### Git (`denolehov/obsidian-git`)

**Enables**: local commits + push from inside Obsidian (`Cmd+P → Obsidian Git: Create backup`). See [CUSTOMIZATION-GUIDE](./CUSTOMIZATION-GUIDE.md#vault-sync-options) for the full backup strategy.

**Settings**:
- **Vault Backup Interval (minutes)**: 60
- **Auto Pull Interval (minutes)**: 0 (disable; pull manually to avoid mid-edit conflicts)
- **Commit message**: `vault: auto-backup {{date}}`

### Linter (`platers/obsidian-linter`)

**Enables**: frontmatter validation and normalization on save (alphabetize keys, enforce date format, fill in missing required fields). Pairs perfectly with the frontmatter v1.1 schema in `methodology/FRONTMATTER-SCHEMA.md`.

**Settings**:
- **Lint on save**: ON.
- **YAML Title**: ON, source = filename.
- **Force YAML escape**: ON for fields containing colons (avoids YAML parser breakage on actor names like "APT29 (CozyBear)").

### Citations (`hans/obsidian-citation-plugin`)

**Enables**: academic-style source management. Useful if your dossiers cite > 30 sources per cycle and you want a BibTeX-backed bibliography file.

### Mind Map (`Quorafind/Obsidian-Enhancing-Mindmap`)

**Enables**: actor-cluster visualizations (e.g., FIN7 → splinter groups → tooling overlap → infrastructure providers). Render any markdown bullet list as a mind map with one command.

---

## Recommended install order

1. Dataview, Templater (Tier 1) — restart.
2. Periodic Notes, Tasks, Calendar (Tier 2) — restart.
3. Style Settings + your chosen theme — restart.
4. Quick Switcher++ + remap `Cmd+O` (see [DAILY-DRIVER-WORKFLOW](./DAILY-DRIVER-WORKFLOW.md#hotkeys)).
5. Excalidraw + first test diagram in `03-Campaigns/_diagrams/`.
6. Git + first manual commit to verify the auth path.
7. Iconize + Linter last (purely cosmetic / validation polish).

---

## Verifying the install

After Tier 1 is enabled, open `00-Cockpit/INDEX.md`. You should see Dataview tables populating with the example synthetic cycle data shipped under `examples/`. If the tables render as raw `dataview` code blocks, Dataview is not enabled or you opened the file before the plugin finished loading — toggle the plugin off / on and re-open.

After Templater is enabled, run `Cmd+P → Templater: Create new note from template → cycle-delta.md`. A new file should appear under `02-Briefings/cycle-deltas/` with `date_created`, `cycle`, and `cycle_window` already populated. If you see literal `<% tp.date.now(...) %>` strings, Templater is not configured — recheck the template folder path.

---

## When something breaks

- **Cockpit shows "Dataview: Evaluation Error"**: open the offending query, paste it into `Cmd+P → Dataview: Drop and rebuild index`, then re-open. 90% of the time it is a typo in a field name or a stale index.
- **Templater inserts literal `<% %>` text**: template folder path is wrong, or the trigger-on-creation flag is off.
- **Periodic Notes opens an empty file**: template path is wrong in the Periodic Notes settings (not Templater settings — they have separate config).
- **Graph view is empty**: you are filtering on a tag that no note carries. Clear filters and re-apply.

For deeper troubleshooting, see [DAILY-DRIVER-WORKFLOW § Search-driven recall](./DAILY-DRIVER-WORKFLOW.md#search-driven-recall) — the command palette + log pane is usually the fastest diagnostic.
