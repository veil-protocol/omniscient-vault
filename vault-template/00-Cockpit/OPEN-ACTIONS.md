---
tags: [cockpit, dataview-driven, actions]
aliases: [Open Actions, Action Board]
date_created: 2099-01-01
last_updated: 2099-01-01
template_version: 1.1
quality: A+
validation_status: validated
---

# Open Actions Dashboard

> All open action items across the vault, sliced by priority, due date, age,
> and owner. Live dataview.

---

## P0 — drop everything

```dataview
TABLE WITHOUT ID
  file.link AS "Source",
  action AS "Action",
  owner AS "Owner",
  due AS "Due"
FROM ""
WHERE action_status = "open" AND priority = "P0"
SORT due ASC
```

---

## P1 — this cycle

```dataview
TABLE WITHOUT ID
  file.link AS "Source",
  action AS "Action",
  owner AS "Owner",
  due AS "Due"
FROM ""
WHERE action_status = "open" AND priority = "P1"
SORT due ASC
```

---

## P2 — this week

```dataview
TABLE WITHOUT ID
  file.link AS "Source",
  action AS "Action",
  owner AS "Owner",
  due AS "Due"
FROM ""
WHERE action_status = "open" AND priority = "P2"
SORT due ASC
```

---

## P3 — backlog

```dataview
TABLE WITHOUT ID
  file.link AS "Source",
  action AS "Action",
  owner AS "Owner"
FROM ""
WHERE action_status = "open" AND priority = "P3"
SORT date_created ASC
```

---

## Due this week

```dataview
TABLE WITHOUT ID
  file.link AS "Source",
  priority AS "Priority",
  action AS "Action",
  owner AS "Owner",
  due AS "Due"
FROM ""
WHERE action_status = "open" AND due >= date(today) AND due <= date(today) + dur(7 days)
SORT due ASC
```

---

## PERSISTING — open >7 days

```dataview
TABLE WITHOUT ID
  file.link AS "Source",
  priority AS "Priority",
  action AS "Action",
  owner AS "Owner",
  date(today) - date(date_created) AS "Age"
FROM ""
WHERE action_status = "open" AND date_created < date(today) - dur(7 days)
SORT date_created ASC
```

---

## Per-owner breakdown

```dataview
TABLE WITHOUT ID
  owner AS "Owner",
  length(rows) AS "Open count"
FROM ""
WHERE action_status = "open"
GROUP BY owner
SORT length(rows) DESC
```

---

## Navigation

- [[INDEX]] — vault home
- [[ACTIVE-CYCLE]] — current cycle dashboard
