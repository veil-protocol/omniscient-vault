# 02 — Briefings

## Purpose

Cycle-bounded analytic products. Two artifact types live here:

- **Full dossiers** (top of this folder) — 28-section structured BLUF dossier
  for each major cycle boundary (typically AM and/or PM each operational day).
- **Cycle-delta briefs** (`cycle-deltas/` subdirectory) — short
  (~1-page) summaries of what changed *between* full dossiers.

Both artifact types are immutable once published. Errata go in a new note,
linked from the original.

---

## What goes where

| Artifact | Location | Cadence |
|---|---|---|
| Full dossier | `02-Briefings/DOSSIER-YYYY-MM-DD-{am\|pm}.md` | Per major cycle (e.g. daily AM) |
| Cycle-delta brief | `02-Briefings/cycle-deltas/DELTA-YYYY-MM-DD-{am\|pm}.md` | Between dossiers (typically PM if dossier is AM-only) |
| Errata / amendment | `02-Briefings/AMEND-<orig-filename>.md` | As needed, linked from original |

---

## Frontmatter requirements

### Dossier (`99-Templates/dossier-template.md`)

```yaml
cycle: YYYY-MM-DD-{am|pm}
prior_cycle: YYYY-MM-DD-{am|pm}|none
posture: NORMAL|ELEVATED|HIGH|CRITICAL
p1_count: N
p2_count: N
p3_count: N
linked_carry_overs: []
linked_campaigns: []
linked_actors: []
generator: <author or pipeline ID>
classification: TLP:GREEN|TLP:AMBER|TLP:RED
```

### Cycle-delta brief (`99-Templates/cycle-delta-brief-template.md`)

```yaml
cycle_date: YYYY-MM-DD-{am|pm}
cycle_type: am|pm|mega-catchup|emergency
prior_dossier_ref: <filename>
linked_carry_overs: []
linked_actors: []
```

---

## Dataview examples

### Most recent dossier

````dataview
TABLE cycle, posture, p1_count, p2_count
FROM "02-Briefings"
WHERE contains(file.name, "DOSSIER-")
SORT cycle DESC
LIMIT 1
````

### Last 7 cycle-delta briefs

````dataview
TABLE cycle_date, cycle_type, file.link AS "Delta"
FROM "02-Briefings/cycle-deltas"
SORT cycle_date DESC
LIMIT 7
````

### Dossiers at CRITICAL posture

````dataview
TABLE cycle, posture, p1_count
FROM "02-Briefings"
WHERE posture = "CRITICAL"
SORT cycle DESC
````
