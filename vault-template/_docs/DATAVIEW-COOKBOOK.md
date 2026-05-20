<!--
SPDX-License-Identifier: MIT
Copyright (c) 2099 Omniscient Vault contributors
Licensed under the MIT License. See LICENSE in the repo root.
-->

# Dataview Cookbook

Deep tutorial + 20+ copy-pastable query patterns powering the cockpit, the trackers, and the cycle-authoring workflow. Every pattern is generic — no insurer or sector-specific data baked in.

Cross-references: [OBSIDIAN-PLUGIN-GUIDE § Dataview](./OBSIDIAN-PLUGIN-GUIDE.md#dataview-blacksmithguobsidian-dataview) · [LINKING-CONVENTIONS](./LINKING-CONVENTIONS.md) · [TEMPLATER-COOKBOOK](./TEMPLATER-COOKBOOK.md)

---

## 60-second primer

Dataview is a query language layered on top of your vault's frontmatter and content. Three query shapes cover almost everything:

```dataview
TABLE col1, col2, col3
FROM "folder/path"
WHERE field_name = "value"
SORT field_name DESC
LIMIT 10
```

- **TABLE / LIST / TASK** — output shape.
- **FROM** — source folder or `#tag` (multiple sources can be `OR`-ed).
- **WHERE** — filter expression. Supports `=`, `!=`, `contains()`, `>`, `<`, `&`, `|`.
- **SORT** — order. Can chain multiple sort keys.
- **LIMIT** — cap rows.
- **GROUP BY** — bucket rows. Often paired with `length(rows)` to count per bucket.

Field references use bare names (`priority`) or `file.name` / `file.mtime` / `file.tags` for metadata. Inline-block queries use `= dv.pages(...).length` syntax embedded in prose.

---

## Inline queries vs block queries

Block query (full table, multi-line):

````markdown
```dataview
TABLE priority, threatcon_contribution
FROM "01-Advisory-Ingestion"
WHERE cycle = "2099-12-31-am"
```
````

Inline query (single value, embedded in prose):

```markdown
This cycle ingested `= length(dv.pages('"01-Advisory-Ingestion"').where(p => p.cycle = "2099-12-31-am"))` advisories.
```

Use blocks for cockpit dashboards. Use inline for living counters inside dossier prose.

---

## The 20 patterns

### 1. Recent N cycle dossiers

```dataview
TABLE
  cycle AS "Cycle",
  cycle_window AS "Window",
  threatcon AS "THREATCON",
  file.mtime AS "Modified"
FROM "02-Briefings/cycle-deltas"
SORT file.mtime DESC
LIMIT 10
```

Powers `00-Cockpit/INDEX.md` "recent cycles" widget.

### 2. Open action items by priority + due date

```dataview
TABLE
  ai_id AS "AI",
  priority AS "Pri",
  due_date AS "Due",
  assignee AS "Owner"
FROM "05-Trackers"
WHERE status = "open" AND ai_id
SORT priority ASC, due_date ASC
```

The cockpit's `OPEN-ACTIONS.md` page is essentially this query with a few extra columns.

### 3. Action items overdue

```dataview
TABLE
  ai_id AS "AI",
  priority AS "Pri",
  due_date AS "Due",
  (date(today) - date(due_date)).days AS "Days Late"
FROM "05-Trackers"
WHERE status = "open" AND due_date AND date(due_date) < date(today)
SORT due_date ASC
```

Surfaces stale action items immediately. Run before every cycle.

### 4. Action items persisting > 7 days

```dataview
TABLE
  ai_id AS "AI",
  date_created AS "Opened",
  (date(today) - date(date_created)).days AS "Age (days)"
FROM "05-Trackers"
WHERE status = "open" AND date_created
  AND (date(today) - date(date_created)).days > 7
SORT date_created ASC
```

Long-lived open AIs deserve either escalation (promote to strategic memo SEED) or closure with explanation. This query forces the conversation.

### 5. KAC entries by status with corroboration count

```dataview
TABLE
  ka_id AS "KA",
  claim AS "Claim",
  status AS "Status",
  length(corroborators) AS "Corroborators"
FROM "05-Trackers"
WHERE ka_id
SORT status ASC, length(corroborators) DESC
```

KAC = Key Analytic Claims. The corroborator count helps prioritize which claims need additional sources.

### 6. Active campaigns by tier + freshness

```dataview
TABLE
  camp_id AS "Campaign",
  tier AS "Tier",
  last_validated_date AS "Last Validated",
  (date(today) - date(last_validated_date)).days AS "Days Stale"
FROM "03-Campaigns/active"
SORT tier ASC, last_validated_date ASC
```

Anything stale > 14 days for Tier-1 or > 30 days for Tier-2 deserves a re-validation pass or archival.

### 7. Actor mentions this month

```dataview
TABLE WITHOUT ID
  actor AS "Actor",
  length(rows) AS "Mentions"
FROM "01-Advisory-Ingestion" OR "02-Briefings"
FLATTEN actors AS actor
WHERE date(file.cday).month = date(today).month
GROUP BY actor
SORT length(rows) DESC
LIMIT 15
```

Shows the hottest actors right now. Useful at month-end to decide which actor profiles need a refresh.

### 8. Threat-actor profiles needing quality promotion

```dataview
TABLE
  file.link AS "Actor",
  confidence AS "Confidence",
  length(file.outlinks) AS "Outlinks",
  file.mtime AS "Last Touched"
FROM "04-Library/threat-actors"
WHERE confidence = "low" OR length(file.outlinks) < 5
SORT file.mtime ASC
```

A confidence label of "low" or sparse outlinks (under 5) flags a profile that has not been enriched. Pair with the corroboration query (#5) to drive promotion.

### 9. Cycle-streak counter (consecutive HIGH-or-CRITICAL THREATCON)

```dataviewjs
const pages = dv.pages('"02-Briefings/cycle-deltas"')
  .sort(p => p.cycle, 'desc')
  .array();
let streak = 0;
for (const p of pages) {
  if (p.threatcon === "HIGH" || p.threatcon === "CRITICAL") streak++;
  else break;
}
dv.paragraph(`**Current HIGH/CRITICAL streak**: ${streak} consecutive cycles`);
```

DataviewJS escape hatch — DQL alone cannot do consecutive-sequence logic.

### 10. THREATCON trend over last 30 days

```dataview
TABLE WITHOUT ID
  cycle AS "Cycle",
  threatcon AS "THREATCON"
FROM "02-Briefings/cycle-deltas"
WHERE date(file.cday) >= date(today) - dur(30 days)
SORT cycle DESC
```

Render as a sparkline manually by reading off the column. For a true sparkline, pipe to the Charts plugin.

### 11. P1 items aggregated by source domain

```dataview
TABLE WITHOUT ID
  source_domain AS "Source",
  length(rows) AS "P1 Count"
FROM "01-Advisory-Ingestion"
WHERE priority = "P1"
GROUP BY source_domain
SORT length(rows) DESC
LIMIT 20
```

Tells you which feeds are dominating your P1 pipeline. Useful for feed-list curation.

### 12. CVE priority list (CVSS-weighted)

```dataview
TABLE
  cve_id AS "CVE",
  cvss_v3 AS "CVSS",
  exploit_status AS "Exploit",
  affected_product AS "Product",
  date_disclosed AS "Disclosed"
FROM "05-Trackers"
WHERE cve_id
SORT cvss_v3 DESC, exploit_status DESC
LIMIT 25
```

Example row: CVE-2099-99999, CVSS 9.8, exploit_status "ITW", Acme HTTP Server 4.x. Defaults to top 25; tune `LIMIT` per cycle.

### 13. Watch countdown table

```dataview
TABLE
  watch_id AS "Watch",
  description AS "Watch For",
  expected_window AS "Window",
  (date(expected_window) - date(today)).days AS "Days Out"
FROM "05-Trackers"
WHERE watch_id AND status = "active"
SORT expected_window ASC
```

W-XX entries represent operator-defined "watch for X to happen by Y." The countdown column tells you which are imminent.

### 14. Strategic memo SEED status

```dataview
TABLE
  ai_id AS "Originating AI",
  memo_status AS "Status",
  due_date AS "Due"
FROM "06-Strategic-Memos"
WHERE memo_status
SORT
  choice(memo_status = "draft", 1,
   choice(memo_status = "polishing", 2,
    choice(memo_status = "sent", 3, 4))) ASC,
  due_date ASC
```

Surfaces the memo pipeline. Operators usually keep 2-5 active memos; more than that is a productivity smell.

### 15. Per-actor MITRE ATT&CK technique coverage

```dataview
TABLE WITHOUT ID
  actor AS "Actor",
  length(unique(techniques)) AS "Unique TTPs"
FROM "04-Library/threat-actors"
FLATTEN attck_techniques AS techniques
FLATTEN actor_name AS actor
GROUP BY actor
SORT length(unique(techniques)) DESC
LIMIT 20
```

Shows which actor profiles have the deepest TTP enrichment. Low counts flag profiles that need a TTP-extraction pass.

### 16. Frontmatter validator — notes missing required fields

```dataviewjs
const required = ["cycle", "priority", "source_domain"];
const candidates = dv.pages('"01-Advisory-Ingestion"');
const broken = candidates.where(p => required.some(f => !p[f]));
dv.table(["File", "Missing"],
  broken.map(p => [
    p.file.link,
    required.filter(f => !p[f]).join(", ")
  ])
);
```

Run weekly. Anything that surfaces here breaks downstream cockpit queries silently.

### 17. Tag co-occurrence

```dataviewjs
const pairs = {};
for (const p of dv.pages()) {
  const tags = Array.from(p.file.tags).map(t => t.toString());
  for (let i = 0; i < tags.length; i++) {
    for (let j = i + 1; j < tags.length; j++) {
      const key = [tags[i], tags[j]].sort().join(" + ");
      pairs[key] = (pairs[key] || 0) + 1;
    }
  }
}
const rows = Object.entries(pairs)
  .sort((a, b) => b[1] - a[1])
  .slice(0, 25);
dv.table(["Tag pair", "Count"], rows);
```

Reveals implicit clusters in the vault. If `#actor/apt-acme + #malware/acmestealer` co-occurs in 47 notes, that is a knowledge-graph edge worth a wikilink.

### 18. Recently-modified notes (editor workflow)

```dataview
TABLE file.mtime AS "Modified", file.folder AS "Folder"
FROM ""
WHERE file.mtime >= date(today) - dur(2 days)
SORT file.mtime DESC
LIMIT 30
```

Pin this to a workspace pane — "what was I editing recently across the vault?"

### 19. Notes by file size

```dataviewjs
const pages = dv.pages('"02-Briefings/cycle-deltas"').array();
const withSize = await Promise.all(pages.map(async p => {
  const file = app.vault.getAbstractFileByPath(p.file.path);
  return { link: p.file.link, kb: (file.stat.size / 1024).toFixed(1) };
}));
withSize.sort((a, b) => b.kb - a.kb);
dv.table(["File", "Size (KB)"], withSize.slice(0, 20).map(r => [r.link, r.kb]));
```

Cycle dossiers > 60KB are usually bloated. The shipped methodology targets 28-section dossiers at ~30-50KB each.

### 20. Broken wikilink checker

```dataviewjs
const broken = [];
for (const p of dv.pages()) {
  for (const link of p.file.outlinks) {
    const target = app.metadataCache.getFirstLinkpathDest(link.path, p.file.path);
    if (!target) broken.push({ src: p.file.link, link: link.path });
  }
}
dv.table(["Source", "Broken Link"], broken.map(b => [b.src, b.link]));
```

Run weekly to catch link rot. Empty result = healthy vault.

---

## Performance

Dataview re-evaluates every query on every render. On vaults > 2k notes, performance matters.

- **`FROM "folder"` is cheaper than `WHERE contains(file.folder, "folder")`** — the former uses the folder index, the latter does a string scan.
- **Avoid cartesian queries**. `FLATTEN a` + `FLATTEN b` on a 1k-page set with 10-element arrays produces 100k rows.
- **Cache via inline computation**. If a query is expensive and the result is reused in multiple panes, compute once via DataviewJS into a frontmatter field on a "summary" note and read from there.
- **Set the refresh interval to 5000 ms** if the cockpit feels sluggish (see [OBSIDIAN-PLUGIN-GUIDE § Dataview](./OBSIDIAN-PLUGIN-GUIDE.md#dataview-blacksmithguobsidian-dataview)).
- **LIMIT defensively**. Even on small vaults, a `LIMIT 50` is friendlier to render than an unbounded query.

---

## When to escalate from DQL to JavaScript

DQL is sufficient for 80% of cockpit queries. Escalate to DataviewJS when you need:

- Sequence logic across sorted rows (consecutive streaks, longest gap)
- Conditional aggregation (sum X if Y else sum Z)
- File system metadata not exposed via frontmatter (file size, content hash)
- Multi-source joins with key-based matching
- Anything that requires `await` (filesystem reads, network calls)

**Security**: DataviewJS runs in the renderer with full DOM access. Only enable it if you trust every author of the vault. The shipped cookbook queries are all read-only and side-effect-free; review any third-party DataviewJS before pasting it in.

---

## Debugging

- **Empty result, expected rows**: open the source file, verify the frontmatter field name matches exactly (case + dash insensitive but still typo-sensitive). Try `WHERE field_name` without a comparator to test presence.
- **"Evaluation Error"**: usually a typo in DQL syntax. The error message includes a position pointer. Common: forgot a comma after a TABLE column, used `==` instead of `=`.
- **Stale data**: `Cmd+P → Dataview: Drop and rebuild index`. Affects the whole vault.
- **Inline query renders literally**: missing the `=` prefix, or the inline-query plugin setting is off.

---

## The cockpit composition

The three cockpit pages compose the 20 patterns into operator-facing dashboards:

- **`00-Cockpit/INDEX.md`**: patterns 1, 6, 10, 11, 15 + curated MOC links. The vault's home page.
- **`00-Cockpit/ACTIVE-CYCLE.md`**: patterns 2, 3, 5, 12, 13 filtered to the active cycle window. Where the operator lives during a cycle.
- **`00-Cockpit/OPEN-ACTIONS.md`**: patterns 2, 3, 4, 14 + Tasks-plugin filters for `- [ ]` checkboxes. The "what am I behind on?" view.

Open the cockpit pages in source mode to see how the patterns compose. Treat them as a starting point — every operator eventually tweaks the column set, sort order, or thresholds to match their cadence. Keep tweaks in a personal fork; commit only patterns that generalize.
