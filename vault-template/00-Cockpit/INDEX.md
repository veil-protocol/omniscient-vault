---
tags: [cockpit, dataview-driven]
aliases: [Vault Home, Cockpit Home, INDEX]
date_created: 2099-01-01
last_updated: 2099-01-01
template_version: 1.1
quality: A+
validation_status: validated
---

# Vault Home — Cockpit INDEX

> **You never hand-edit this file.** Every panel is a dataview query reflecting
> the rest of the vault. If a panel is empty, you have not yet authored an
> artifact that matches the query.

---

## Most recent dossier

```dataview
TABLE WITHOUT ID
  file.link AS "Dossier",
  cycle AS "Cycle",
  posture AS "Posture",
  p1_count AS "P1",
  p2_count AS "P2"
FROM "02-Briefings"
WHERE contains(file.name, "DOSSIER-")
SORT cycle DESC
LIMIT 1
```

---

## Open carry-overs (status != closed)

```dataview
TABLE WITHOUT ID
  file.link AS "Tracker",
  cycle_count AS "Cycles persisted",
  status AS "Status",
  owner AS "Owner"
FROM "05-Trackers"
WHERE tracker_type = "carry-over" AND status != "closed"
SORT cycle_count DESC
LIMIT 20
```

---

## Open action items by priority

```dataview
TABLE WITHOUT ID
  file.link AS "Source",
  priority AS "Priority",
  action AS "Action",
  owner AS "Owner",
  due AS "Due"
FROM ""
WHERE action_status = "open"
SORT priority ASC, due ASC
LIMIT 25
```

---

## Latest 7 cycle-delta briefs

```dataview
TABLE WITHOUT ID
  file.link AS "Delta brief",
  cycle_date AS "Cycle",
  cycle_type AS "Type"
FROM "02-Briefings/cycle-deltas"
SORT cycle_date DESC
LIMIT 7
```

---

## Active campaigns by tier

```dataview
TABLE WITHOUT ID
  tier AS "Tier",
  length(rows) AS "Count"
FROM "03-Campaigns"
WHERE contains(status, "active")
GROUP BY tier
SORT tier ASC
```

---

## Threat-actor count by tier

```dataview
TABLE WITHOUT ID
  tier AS "Tier",
  length(rows) AS "Actors"
FROM "04-Library/threat-actors"
GROUP BY tier
SORT tier ASC
```

---

## Recent advisory ingestion (last 7 days)

```dataview
TABLE WITHOUT ID
  file.link AS "Advisory",
  ingest_date AS "Ingested",
  grade AS "Grade",
  relevance AS "Relevance"
FROM "01-Advisory-Ingestion"
WHERE ingest_date >= date(today) - dur(7 days)
SORT ingest_date DESC
```

---

## Navigation

- [[ACTIVE-CYCLE]] — current cycle dashboard
- [[OPEN-ACTIONS]] — action items board
- [[../README|Vault README]]
- [[../99-Templates/dossier-template|Dossier template]]
