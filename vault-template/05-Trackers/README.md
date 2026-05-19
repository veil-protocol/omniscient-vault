# 05 — Trackers

## Purpose

The **persistence layer**. Trackers are mutable, append-and-update tables that
the rest of the vault references. Four trackers ship:

| Tracker | Purpose |
|---|---|
| `carry-over-master-tracker.md` | Open items that persist across cycles |
| `cve-priority-tracker.md` | CVEs ranked by exploitation/relevance |
| `actor-tempo-tracker.md` | Per-actor mention count per month |
| `CRITICAL-THREATCON-LOG.md` | Append-only log of CRITICAL declarations |

---

## Carry-over master tracker

Each row = one open item that has appeared in ≥1 dossier and is not yet closed.
Required columns: `CO-ID`, `title`, `status` (open / advancing / blocked /
closed), `cycle_count` (how many cycles persisted), `owner`, `next-action`,
`opened`, `last-touched`.

Promote to **CISO-tier** if `cycle_count >= 4`. The cockpit's
`OPEN-ACTIONS.md` surfaces these automatically.

## CVE priority tracker

Each row = one CVE the team is actively prioritising. Columns: `CVE-ID`,
`CVSS`, `EPSS`, `KEV` (Y/N), `vendor-confirmed-exploit` (Y/N), `our-tier`
(P0/P1/P2/P3), `status`, `last-touched`.

## Actor tempo tracker

One file per month: `actor-tempo-YYYY-MM.md`. Columns: actor-id, mentions, new
campaigns, new advisories, trend (up/flat/down). The cycle-delta brief reads
this to spot tempo shifts.

## Critical THREATCON log

Append-only. Every time the team declares THREATCON CRITICAL, add a row:
`timestamp`, `trigger`, `decision-maker`, `actions-taken`, `resolved-at`,
`resolution-notes`. Never modify a prior row; add an amendment row instead.

---

## Frontmatter for tracker files themselves

```yaml
tracker_type: carry-over|cve-priority|actor-tempo|threatcon-log
last_updated: YYYY-MM-DD
template_version: 1.1
quality: A+
```

---

## Dataview examples

### All open CISO-tier carry-overs

````dataview
TABLE cycle_count, status, owner, next-action
FROM "05-Trackers"
WHERE tracker_type = "carry-over" AND cycle_count >= 4 AND status != "closed"
SORT cycle_count DESC
````

### CVE P0 / P1 not closed

````dataview
TABLE CVE-ID, CVSS, EPSS, our-tier, status
FROM "05-Trackers"
WHERE tracker_type = "cve-priority" AND (our-tier = "P0" OR our-tier = "P1") AND status != "closed"
SORT our-tier ASC
````
