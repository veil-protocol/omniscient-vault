# 01 — Advisory Ingestion

## Purpose

One note per external advisory. This is the **ingestion firehose** — every
CERT bulletin, vendor security advisory, OSINT report, regulator notice, or
incident-response writeup that crosses your desk gets a note here.

This folder is intentionally append-heavy. Notes are short (≤1 page),
date-stamped, and graded on ingest. They feed three things:

- The **cockpit's "recent advisories" panel** (`00-Cockpit/INDEX.md`)
- The next **dossier's P1/P2 pipeline**
- The **carry-over tracker** when an advisory turns out to persist across
  cycles

---

## What artifacts go here

- Vendor security advisories (Microsoft, Cisco, Fortinet, etc.)
- CERT / CSIRT bulletins (CISA, JPCERT, NCSC, etc.)
- OSINT incident writeups (security-vendor blogs, researcher posts)
- Regulator notices (sector-specific)
- IR firm retrospectives

Do **not** put here:

- Full dossiers → `02-Briefings/`
- Multi-cycle campaign tracking → `03-Campaigns/`
- Durable actor or malware profiles → `04-Library/`
- Internal IR findings → out-of-scope for this public scaffold

---

## Frontmatter requirements

Use `99-Templates/advisory-ingestion-template.md`. Required fields:

```yaml
cti_id: CTI-NNNN           # monotonic, no gaps
ingest_date: YYYY-MM-DD
grade: A1|A2|B2|B3|C3|D4   # Admiralty source-reliability + info-credibility
relevance: tier-1|tier-2|tier-3|tier-4|reference-only
freshness_ttl_days: 7|30|90|365
linked_actors: []          # [[wiki-links]] to 04-Library/threat-actors
linked_techniques: []      # [[wiki-links]] to 04-Library/techniques
linked_carry_overs: []     # CO-NN IDs from 05-Trackers
sources: []                # URLs
pir: []                    # which PIRs this informs (PIR-1..7)
```

If a field is missing, the cockpit will not surface this advisory.

---

## Dataview examples

### Last 7 days of advisories

````dataview
TABLE grade, relevance, file.link AS "Advisory"
FROM "01-Advisory-Ingestion"
WHERE ingest_date >= date(today) - dur(7 days)
SORT ingest_date DESC
````

### All tier-1 advisories ever

````dataview
TABLE ingest_date, grade, file.link AS "Advisory"
FROM "01-Advisory-Ingestion"
WHERE relevance = "tier-1"
SORT ingest_date DESC
````

### Advisories with no linked actor (triage gap)

````dataview
TABLE ingest_date, grade, relevance
FROM "01-Advisory-Ingestion"
WHERE length(linked_actors) = 0
SORT ingest_date DESC
````
