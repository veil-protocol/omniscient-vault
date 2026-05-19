# 03 — Campaigns

## Purpose

A **campaign card** is created when a pattern sustains across **two or more
cycles** with at least one independent corroborating source. This is the
promotion gate from "interesting observation" to "tracked adversary activity."

Campaigns are durable. They live across many dossiers, may span months, and
typically have an assigned analyst or team accountable for the tracking.

---

## Promotion criteria (do not bypass)

A pattern is eligible for a campaign card when **all four** are true:

1. The pattern appears in ≥2 cycle dossiers (consecutive or not).
2. At least 2 independent sources (different vendors / CERTs / outlets) corroborate.
3. A primary actor (or actor cluster) can be named with `confidence >= 0.5`.
4. At least one technique from `04-Library/techniques/` is linkable.

If any of the four is false, the pattern stays in
`01-Advisory-Ingestion/` (or escalates to `05-Trackers/carry-over-master-tracker.md`)
until the criteria are met.

---

## Frontmatter requirements

Use `99-Templates/campaign-card-template.md`. Required:

```yaml
campaign_id: CAMP-YYYY-NNN          # year-prefixed, monotonic
tier: tier-1|tier-2|tier-3|tier-4   # tier-1 = active high-impact, tier-4 = monitor
status: active-expanding|active-sustained|dormant|closed
primary_actor: <actor-id or "unknown">
primary_objective: <one-line>
first_observed: YYYY-MM-DD
last_observed: YYYY-MM-DD
confidence: 0-1
linked_actors: []
linked_techniques: []
linked_advisories: []                # CTI-NNNN IDs from 01-Advisory-Ingestion
sources: []
pir: []
```

---

## Dataview examples

### Active campaigns by tier

````dataview
TABLE campaign_id, tier, primary_actor, last_observed
FROM "03-Campaigns"
WHERE contains(status, "active")
SORT tier ASC, last_observed DESC
````

### Campaign count by tier

````dataview
TABLE length(rows) AS "Count"
FROM "03-Campaigns"
WHERE contains(status, "active")
GROUP BY tier
SORT tier ASC
````

### Stale campaigns (no update >30d, still marked active)

````dataview
TABLE campaign_id, tier, last_observed
FROM "03-Campaigns"
WHERE contains(status, "active") AND last_observed < date(today) - dur(30 days)
SORT last_observed ASC
````
