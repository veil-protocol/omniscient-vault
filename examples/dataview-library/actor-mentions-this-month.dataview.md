# Actor mentions this month — derived from advisories

## Snippet

````dataview
TABLE WITHOUT ID
  length(rows) AS "Mentions",
  rows.file.link AS "Advisories"
FROM "01-Advisory-Ingestion"
WHERE ingest_date >= date(today) - dur(30 days) AND length(linked_actors) > 0
FLATTEN linked_actors AS actor
GROUP BY actor
SORT length(rows) DESC
````

## What it does

Counts mentions of each threat actor across all advisory-ingestion notes from
the last 30 days. Uses `FLATTEN` to expand the per-advisory `linked_actors`
list into one row per (advisory, actor) pair, then groups by actor.

## When to use

Use to feed the monthly `actor-tempo-tracker-YYYY-MM.md` row. Also useful in
the cycle-delta brief when you want to detect tempo shifts ("ACTOR-EXAMPLE-1
has spiked from 2 mentions/month to 11 mentions in the last 30 days").

## Required frontmatter

Each advisory-ingestion note must have `ingest_date` and `linked_actors`
(populated as `[[wiki-links]]` pointing into `04-Library/threat-actors/`).
Empty `linked_actors` arrays are excluded by the WHERE clause.

## Variation: scope to one actor

Replace the GROUP BY with `WHERE contains(linked_actors, "ACTOR-EXAMPLE-1")`
to get a single-actor view ordered by `ingest_date DESC`.
