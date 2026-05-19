---
tags: [cockpit, dataview-driven, active-cycle]
aliases: [Active Cycle, Today's Cycle]
date_created: 2099-01-01
last_updated: 2099-01-01
template_version: 1.1
quality: A+
validation_status: validated
---

# Active Cycle Dashboard

> Snapshot of the **current cycle's posture and outstanding work**. All panels
> are live dataview queries.

---

## THREATCON composite (from most recent dossier)

```dataview
TABLE WITHOUT ID
  posture AS "THREATCON",
  cycle AS "Cycle",
  p1_count AS "P1 items"
FROM "02-Briefings"
WHERE contains(file.name, "DOSSIER-")
SORT cycle DESC
LIMIT 1
```

### THREATCON streak (consecutive non-NORMAL dossiers, most-recent-first)

```dataview
TABLE WITHOUT ID
  cycle AS "Cycle",
  posture AS "Posture"
FROM "02-Briefings"
WHERE contains(file.name, "DOSSIER-") AND posture != "NORMAL"
SORT cycle DESC
LIMIT 10
```

---

## Today's P1 list (advisories ingested today, relevance = tier-1)

```dataview
TABLE WITHOUT ID
  file.link AS "Advisory",
  grade AS "Grade",
  ingest_date AS "Ingested"
FROM "01-Advisory-Ingestion"
WHERE ingest_date = date(today) AND relevance = "tier-1"
SORT ingest_date DESC
```

---

## Current standing watches (with day-countdown)

```dataview
TABLE WITHOUT ID
  file.link AS "Watch",
  watch_id AS "Watch ID",
  watch_until AS "Until",
  date(watch_until) - date(today) AS "Days remaining"
FROM ""
WHERE watch_status = "active" AND watch_until >= date(today)
SORT watch_until ASC
```

---

## Key Assumption Challenge (KAC) — entries by status

```dataview
TABLE WITHOUT ID
  status AS "Status",
  length(rows) AS "Count"
FROM ""
WHERE contains(file.tags, "#kac") OR contains(file.tags, "#KAC")
GROUP BY status
SORT status ASC
```

### KAC entries marked INVALIDATED (most-recent-first)

```dataview
TABLE WITHOUT ID
  file.link AS "KAC Entry",
  ka_id AS "KA-ID",
  invalidation_indicator AS "Invalidation indicator",
  last_updated AS "Last updated"
FROM ""
WHERE (contains(file.tags, "#kac") OR contains(file.tags, "#KAC")) AND status = "invalidated"
SORT last_updated DESC
```

---

## Cycle health checks

```dataview
TABLE WITHOUT ID
  "Last full dossier" AS "Check",
  rows[0].cycle AS "Value"
FROM "02-Briefings"
WHERE contains(file.name, "DOSSIER-")
SORT cycle DESC
LIMIT 1
GROUP BY true
```

---

## Navigation

- [[INDEX]] — vault home
- [[OPEN-ACTIONS]] — action items board
