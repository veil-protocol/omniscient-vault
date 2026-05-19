---
tags: [tracker, threatcon, append-only]
aliases: [Critical THREATCON Log]
tracker_type: threatcon-log
last_updated: 2099-01-01
template_version: 1.1
quality: A+
validation_status: validated
---

# CRITICAL THREATCON Log

> **APPEND-ONLY.** Every CRITICAL declaration appends a row. **Never modify a
> prior row** — add an amendment row referencing the original.

---

| # | Timestamp | Trigger | Decision-maker | Actions taken | Resolved at | Resolution notes |
|---|---|---|---|---|---|---|
| 1 | <YYYY-MM-DD HH:MM> | <FILL IN> | <FILL IN> | <FILL IN> | <YYYY-MM-DD HH:MM> | <FILL IN> |

---

## Append rules

- New CRITICAL declaration → new row, monotonic `#`
- Amendment to an existing row → new row with `# = <orig>.<letter>` (e.g., `1.a`), comment field "amends row 1"
- Resolution → update `Resolved at` and `Resolution notes` on the **original row only**, never the trigger or actions-taken columns
