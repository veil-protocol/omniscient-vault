# Open actions grouped by priority

## Snippet

````dataview
TABLE WITHOUT ID
  priority AS "Priority",
  length(rows) AS "Count",
  rows.file.link AS "Sources"
FROM ""
WHERE action_status = "open" AND priority
GROUP BY priority
SORT priority ASC
````

## What it does

Scans every file in the vault for an `action_status: open` frontmatter field
and groups the results by the `priority` field (`P0`, `P1`, `P2`, `P3`). The
output is one row per priority with a count and the list of source files
that contributed.

## When to use

This is the canonical "what is on our plate?" query. Use it on the
`OPEN-ACTIONS.md` cockpit page, or paste it into a standup note when you need
to communicate workload distribution. The `rows.file.link` column gives
click-through navigation to each source.

## Required frontmatter

Any artifact that wants to be counted must define `action_status` and
`priority`. Advisory, dossier, and cycle-delta templates already include these
fields in their per-row action tables — but only file-level frontmatter is
queryable by Dataview, so artifacts with multiple actions need one file per
action, or a flattened action-items file.
