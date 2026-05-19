# KAC entries by corroboration count

## Snippet

````dataview
TABLE WITHOUT ID
  ka_id AS "KA-ID",
  assumption AS "Assumption",
  status AS "Status",
  length(sources) AS "Sources"
FROM ""
WHERE contains(file.tags, "#kac") OR contains(file.tags, "#KAC")
SORT length(sources) DESC, last_updated DESC
````

## What it does

Lists every Key Assumption Challenge (KAC) entry in the vault, sorted by how
many corroborating sources back it. KAs with the most sources sort first; KAs
with zero sources surface at the bottom of the list and are flagged for review.

## When to use

Run this before every cycle boundary as part of KAC discipline: high-source-count
KAs are stable, but **low-source-count KAs are where the next surprise comes
from**. Pair with a manual review of any KA with `length(sources) <= 1`.

## Required frontmatter

KAC files must have `ka_id`, `assumption`, `status`, `sources` (as a list),
and `last_updated`. Use the `99-Templates/KAC-entry-template.md` to ensure
shape compliance.

## Variation: invalidated KAs only

Add `AND status = "invalidated"` to the WHERE clause to surface only KAs
that have been invalidated — useful for retrospective reviews.
