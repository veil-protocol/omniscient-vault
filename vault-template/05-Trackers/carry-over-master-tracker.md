---
tags: [tracker, carry-over]
aliases: [Carry-Over Tracker, CO Master Tracker]
tracker_type: carry-over
last_updated: 2099-01-01
template_version: 1.1
quality: A+
validation_status: validated
---

# Carry-Over Master Tracker

> One row per open carry-over. Promote to **CISO-tier** if `cycle_count >= 4`.
> The cockpit's `OPEN-ACTIONS.md` surfaces high-cycle-count rows automatically.

---

| CO-ID | Title | Status | Cycles | Owner | Opened | Last touched | Next action |
|---|---|---|---|---|---|---|---|
| CO-001 | <FILL IN> | open | 0 | <FILL IN> | <YYYY-MM-DD> | <YYYY-MM-DD> | <FILL IN> |
| <add rows below> | | | | | | | |

---

## Status vocabulary

- **open** — newly opened or actively worked
- **advancing** — progressing toward closure
- **blocked** — waiting on external dependency
- **escalated** — promoted to CISO-tier (cycle_count >= 4)
- **closed** — resolved; archive after one more cycle

## Dataview rollup — CISO-tier (auto)

```dataview
TABLE WITHOUT ID
  file.link AS "Tracker",
  cycle_count AS "Cycles",
  status AS "Status"
FROM "05-Trackers"
WHERE tracker_type = "carry-over" AND cycle_count >= 4 AND status != "closed"
SORT cycle_count DESC
```
