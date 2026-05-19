# 06 — Strategic Memos

## Purpose

Longer-form analytic products that span multiple cycles or sit above the
cycle cadence. These are **read across the team**, often shared upward, and
sometimes published externally.

Two flavours:

- **SEED memo** — short (1–3 page) analytic seed: thesis + evidence +
  falsification indicator. Written *before* you know the answer.
- **Strategic memo** — a fully expanded analytic product. Grown from a SEED
  after the thesis has matured.

**Always start with a SEED.** The SEED format forces a falsifiable thesis and
an invalidation indicator on page one, which is the discipline that keeps
strategic memos from drifting into opinion.

---

## Frontmatter requirements

Use `99-Templates/strategic-memo-SEED-template.md`. Required:

```yaml
memo_id: MEMO-YYYY-NNN
type: SEED|strategic
thesis: "<one sentence — must be falsifiable>"
invalidation_indicator: "<one sentence — what would prove this wrong>"
confidence: 0-1
linked_campaigns: []
linked_actors: []
linked_techniques: []
sources: []
status: draft|circulating|published|withdrawn
classification: TLP:GREEN|TLP:AMBER|TLP:RED
```

---

## Dataview examples

### Active SEEDs (drafting)

````dataview
TABLE memo_id, thesis, confidence, status
FROM "06-Strategic-Memos"
WHERE type = "SEED" AND status = "draft"
SORT memo_id DESC
````

### Published strategic memos by quarter

````dataview
TABLE memo_id, thesis, file.link
FROM "06-Strategic-Memos"
WHERE type = "strategic" AND status = "published"
SORT memo_id DESC
````

### SEEDs that have aged out (>30 days draft)

````dataview
TABLE memo_id, thesis, date_created
FROM "06-Strategic-Memos"
WHERE type = "SEED" AND status = "draft" AND date_created < date(today) - dur(30 days)
SORT date_created ASC
````
