<!--
SPDX-License-Identifier: MIT
Copyright (c) 2099 Omniscient Vault contributors
Licensed under the MIT License. See LICENSE in the repo root.
-->

# Templater Cookbook

Dynamic templates that turn artifact creation into a single keystroke. Setup, variable reference, scripts, folder-template configuration, and the canonical workflows for each vault artifact type.

Cross-references: [OBSIDIAN-PLUGIN-GUIDE § Templater](./OBSIDIAN-PLUGIN-GUIDE.md#templater-silentvoid13templater) · [VAULT-STRUCTURE-RATIONALE](./VAULT-STRUCTURE-RATIONALE.md) · [DAILY-DRIVER-WORKFLOW](./DAILY-DRIVER-WORKFLOW.md)

---

## Setup

Install the plugin (see [OBSIDIAN-PLUGIN-GUIDE](./OBSIDIAN-PLUGIN-GUIDE.md#templater-silentvoid13templater)), then configure:

- **Template Folder Location**: `99-Templates`
- **Trigger Templater on new file creation**: ON
- **Folder Templates**: one row per work-stream folder mapping to a template file
- **User Scripts Folder Location** (optional): `99-Templates/_scripts`

Verify by `Cmd+N` inside `01-Advisory-Ingestion/`. The new file should already contain frontmatter with today's date populated.

---

## Variable reference

Templater exposes a JavaScript-flavored templating syntax. Code inside `<% ... %>` is evaluated at file creation.

| Variable | Returns | Example |
|---|---|---|
| `<% tp.date.now() %>` | ISO date today | `2099-12-31` |
| `<% tp.date.now("YYYY-MM-DD") %>` | Formatted date | `2099-12-31` |
| `<% tp.date.now("HH:mm") %>` | Time of day | `14:32` |
| `<% tp.date.now("YYYY-MM-DD", -7) %>` | Date arithmetic (7 days ago) | `2099-12-24` |
| `<% tp.file.title %>` | Current file's title | `2099-12-31-cycle-vault-delta-am` |
| `<% tp.file.folder() %>` | Folder name | `cycle-deltas` |
| `<% tp.file.folder(true) %>` | Full folder path | `02-Briefings/cycle-deltas` |
| `<% tp.file.cursor() %>` | Place editor cursor here after insertion | (positions cursor) |
| `<% tp.file.cursor(N) %>` | Numbered cursor stops; press Tab to advance | (multiple stops) |
| `<% tp.system.prompt("Question?") %>` | Modal prompt for user input | (returns user input) |
| `<% tp.system.suggester(items, values) %>` | Dropdown picker | (returns selected value) |
| `<% tp.system.clipboard() %>` | Current clipboard contents | (returns clipboard text) |
| `<% tp.web.daily_quote() %>` | Random quote (network call) | (returns quote) |

For the full surface: `Cmd+P → Templater: Open documentation`.

---

## Frontmatter automation

Auto-filled frontmatter is the highest-leverage use of Templater. Every artifact template should pre-populate at minimum:

```yaml
---
title: "<% tp.file.title %>"
date_created: <% tp.date.now("YYYY-MM-DD") %>
last_updated: <% tp.date.now("YYYY-MM-DD") %>
cycle: <% tp.date.now("YYYY-MM-DD") %>-<% tp.system.suggester(["am", "pm"], ["am", "pm"]) %>
author: operator
---
```

`last_updated` does not auto-update on subsequent edits — use the Linter plugin's "Update last edited" rule for that (see [OBSIDIAN-PLUGIN-GUIDE § Linter](./OBSIDIAN-PLUGIN-GUIDE.md#linter-platersobsidian-linter)).

---

## User input prompts

```javascript
<%*
const tier = await tp.system.suggester(
  ["Tier 1 (active)", "Tier 2 (monitoring)", "Tier 3 (archive)"],
  ["1", "2", "3"]
);
const window = await tp.system.prompt("Cycle window start (YYYY-MM-DD)");
-%>
---
tier: <% tier %>
cycle_window: <% window %>
---
```

The `<%* ... -%>` block executes JavaScript without inserting output; the `<% tier %>` interpolates the captured variable into the template. Note the leading `*` and trailing `-` controlling whitespace.

---

## User scripts

Reusable logic lives in `99-Templates/_scripts/` as `.js` files. Templater auto-loads them as `tp.user.<scriptName>`.

Example — auto-assign next campaign ID. Save as `99-Templates/_scripts/next-campaign-id.js`:

```javascript
async function nextCampaignId(tp) {
  const year = tp.date.now("YYYY");
  const existing = app.vault.getMarkdownFiles()
    .filter(f => f.path.startsWith("03-Campaigns/"))
    .map(f => f.basename)
    .filter(n => n.startsWith(`CAMP-${year}-`))
    .map(n => parseInt(n.replace(`CAMP-${year}-`, ""), 10))
    .filter(n => !isNaN(n));
  const next = existing.length ? Math.max(...existing) + 1 : 1;
  return `CAMP-${year}-${String(next).padStart(3, "0")}`;
}
module.exports = nextCampaignId;
```

Use in a campaign-card template:

```markdown
---
camp_id: <% tp.user.nextCampaignId(tp) %>
---
```

New campaign cards now get a unique, year-scoped, zero-padded ID with zero operator effort.

---

## Folder templates

Folder templates fire automatically when a new file is created inside a registered folder.

Configuration (`Settings → Templater → Folder Templates`):

| Folder | Template |
|---|---|
| `01-Advisory-Ingestion` | `99-Templates/advisory-ingestion.md` |
| `02-Briefings/cycle-deltas` | `99-Templates/cycle-delta.md` |
| `02-Briefings/executive-briefings` | `99-Templates/executive-briefing.md` |
| `03-Campaigns/active` | `99-Templates/campaign-card.md` |
| `04-Library/threat-actors` | `99-Templates/actor-profile.md` |
| `04-Library/malware-families` | `99-Templates/malware-family.md` |
| `04-Library/ttps` | `99-Templates/ttp-note.md` |
| `05-Trackers` | `99-Templates/tracker-entry.md` |
| `06-Strategic-Memos` | `99-Templates/strategic-memo-seed.md` |

**Gotcha**: folder templates only fire on **new file creation**. Moving an existing file into a folder does NOT trigger the template. Always create new artifacts with `Cmd+N` inside the right folder, never by drag-and-drop from elsewhere.

---

## Conditional templates

Branch on file path or user input:

```javascript
<%*
const folder = tp.file.folder(true);
let template;
if (folder.includes("cycle-deltas")) template = "cycle-delta-body";
else if (folder.includes("executive-briefings")) template = "exec-briefing-body";
else template = "generic-body";
const body = await tp.file.include(`[[99-Templates/_partials/${template}]]`);
-%>
<% body %>
```

This lets one entry-point template dispatch to multiple body templates based on context. Useful when several artifact types share frontmatter but differ in body structure.

---

## Dynamic title generation

The file you are creating may need a structured name (date-prefixed cycle artifact, ID-prefixed campaign, etc.). Templater can rename the file as part of creation:

```javascript
<%*
const slug = await tp.system.prompt("Slug for this cycle (e.g., am, pm, catchup)");
const fullName = `${tp.date.now("YYYY-MM-DD")}-cycle-vault-delta-${slug}`;
await tp.file.rename(fullName);
-%>
```

Now the file lands as `2099-12-31-cycle-vault-delta-am.md` regardless of what name `Cmd+N` initially gave it.

---

## Canonical workflow templates

### New cycle dossier

```markdown
---
title: "<% tp.file.title %>"
date_created: <% tp.date.now("YYYY-MM-DD") %>
cycle: <%* const w = await tp.system.suggester(["am","pm"],["am","pm"]); tR += `${tp.date.now("YYYY-MM-DD")}-${w}` -%>
cycle_window: <% tp.date.now("YYYY-MM-DD", -1) %> → <% tp.date.now("YYYY-MM-DD") %>
threatcon: <% tp.system.suggester(["LOW","GUARDED","ELEVATED","HIGH","CRITICAL"], ["LOW","GUARDED","ELEVATED","HIGH","CRITICAL"]) %>
previous_cycle: ""
author: operator
---

# <% tp.file.title %>

## BLUF
<% tp.file.cursor(1) %>

## Key findings
<% tp.file.cursor(2) %>

## Cycle deltas
<% tp.file.cursor(3) %>
```

Three `tp.file.cursor()` stops let the operator Tab between the BLUF, Key Findings, and Deltas sections in order.

### New advisory ingestion note

```markdown
---
title: "<% tp.file.title %>"
date_created: <% tp.date.now("YYYY-MM-DD") %>
cycle: <% tp.date.now("YYYY-MM-DD") %>-<% tp.system.suggester(["am","pm"],["am","pm"]) %>
priority: <% tp.system.suggester(["P0","P1","P2","P3"], ["P0","P1","P2","P3"]) %>
threatcon_contribution: <% tp.system.suggester(["+0","+1","+2","+3"], [0,1,2,3]) %>
source_domain: <% tp.system.prompt("Source domain (e.g., example-vendor.com)") %>
actors: []
malware: []
cves: []
parent_cycle: ""
---

# <% tp.file.title %>

**Source**: <% tp.system.prompt("Source URL") %>

## Summary
<% tp.file.cursor() %>
```

### New campaign card

```markdown
---
title: "<% tp.file.title %>"
camp_id: <% tp.user.nextCampaignId(tp) %>
date_created: <% tp.date.now("YYYY-MM-DD") %>
last_validated_date: <% tp.date.now("YYYY-MM-DD") %>
tier: <% tp.system.suggester(["1","2","3"], ["1","2","3"]) %>
status: active
attributed_actor: <% tp.system.prompt("Primary attributed actor (or 'unknown')") %>
---

# <% tp.file.title %>

## Origin advisory
<% tp.file.cursor(1) %>

## Chain of evidence
<% tp.file.cursor(2) %>

## Key findings
<% tp.file.cursor(3) %>

## Indicators
<% tp.file.cursor(4) %>
```

### New strategic memo SEED

```markdown
---
title: "<% tp.file.title %>"
date_created: <% tp.date.now("YYYY-MM-DD") %>
ai_id: <% tp.system.prompt("Originating AI-NNN reference (e.g., AI-042)") %>
due_date: <% tp.system.prompt("Due date (YYYY-MM-DD)") %>
memo_status: draft
audience: <% tp.system.suggester(["operator","peer-analyst","leadership","external"], ["operator","peer-analyst","leadership","external"]) %>
---

# <% tp.file.title %>

## Origin
![[<% tp.file.cursor(1) %>]]

## Recommendation
<% tp.file.cursor(2) %>

## Evidence chain
<% tp.file.cursor(3) %>
```

The `![[ ]]` embed lets the operator cursor-Tab to the source artifact and the memo will automatically transclude it.

---

## Linter integration

Combine Templater (creation-time auto-fill) with Linter (save-time normalization):

| Concern | Owned by |
|---|---|
| `date_created` initial value | Templater |
| `last_updated` refresh on save | Linter |
| `title` alignment with filename | Linter |
| Sequential ID generation | Templater (user script) |
| Frontmatter key alphabetization | Linter |
| Missing-required-field warning | Linter (or Dataview validator query — see [DATAVIEW-COOKBOOK § pattern 16](./DATAVIEW-COOKBOOK.md#16-frontmatter-validator-notes-missing-required-fields)) |

Don't try to make Templater do save-time work — it only fires on creation. Don't try to make Linter generate IDs — it doesn't see Templater scripts.

---

## Anti-patterns

- **Don't over-template.** If a field genuinely varies per artifact (free-text summary, judgment-call confidence rating), leave it blank for the operator to fill. Templates that pre-fill with "PLACEHOLDER" or "TODO" become invisible — the operator forgets to update them.
- **Don't embed Dataview blocks inside templates that get repeated heavily.** Each instance becomes a query that re-evaluates on every render. Use one cockpit-level Dataview instead.
- **Don't depend on tp.web.* for required fields.** Network calls fail; if a template requires online resources to fire, it will silently produce broken artifacts during outages.
- **Don't auto-fill the operator's analytic judgment.** Confidence ratings, threat assessments, source-credibility scores — these must come from a human read of the source material. Templater can scaffold the structure; only an operator can fill the substance.
- **Don't share templates with personal hotkeys baked in.** Templater supports per-template hotkey bindings via the plugin settings; keep those in your personal vault config, not in `99-Templates/`.
