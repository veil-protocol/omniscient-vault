# Recent cycles — last N dossiers

## Snippet

````dataview
TABLE WITHOUT ID
  file.link AS "Dossier",
  cycle AS "Cycle",
  posture AS "Posture",
  p1_count AS "P1",
  p2_count AS "P2"
FROM "02-Briefings"
WHERE contains(file.name, "DOSSIER-")
SORT cycle DESC
LIMIT 10
````

## What it does

Lists the most recent 10 dossier files in `02-Briefings/`, sorted by the
`cycle` frontmatter field (which encodes the cycle identifier as
`YYYY-MM-DD-am` or `YYYY-MM-DD-pm`). For each dossier, it shows the cycle ID,
posture (`NORMAL` / `ELEVATED` / `HIGH` / `CRITICAL`), and the P1 and P2 item
counts at the time the dossier was authored.

## When to use

Drop this into a cockpit page, an executive-briefing prep note, or anywhere you
want a quick at-a-glance picture of recent operational tempo. Bump `LIMIT 10`
up or down depending on screen real estate. To filter to only AM cycles, add
`AND contains(cycle, "am")` to the WHERE clause.

## Required frontmatter

Each dossier file must have `cycle`, `posture`, `p1_count`, and `p2_count`
defined. Missing fields render as blank rows.
