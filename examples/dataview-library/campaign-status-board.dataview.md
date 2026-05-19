# Campaign status board

## Snippet

````dataview
TABLE WITHOUT ID
  campaign_id AS "ID",
  tier AS "Tier",
  status AS "Status",
  primary_actor AS "Primary actor",
  last_observed AS "Last observed"
FROM "03-Campaigns"
WHERE status != "closed"
SORT tier ASC, last_observed DESC
````

## What it does

Lists every non-closed campaign sorted by tier (most critical first), then by
recency. Each row shows the canonical campaign ID, current tier, status
(`active-expanding` / `active-sustained` / `dormant`), the primary attributed
actor, and when the campaign was last observed in fresh evidence.

## When to use

This is the **operational view** of the campaign tracker. Drop it into the
cockpit, into the dossier's CAMPAIGN TRACKER section, or into any briefing
where the audience needs to know what is actively being tracked. Pair with
`active-campaign-count-by-tier` (a `GROUP BY tier` variant) for a numerical
summary.

## Required frontmatter

Each campaign card needs `campaign_id`, `tier`, `status`, `primary_actor`,
and `last_observed`. The campaign-card template enforces this.

## Variation: stale-campaign hunt

To surface campaigns marked active but with no recent evidence, replace the
WHERE with:

````dataview
WHERE contains(status, "active") AND last_observed < date(today) - dur(30 days)
````

Stale active-campaign rows are a quality signal — either the campaign needs
new evidence, needs to be marked `dormant`, or needs to be closed.
