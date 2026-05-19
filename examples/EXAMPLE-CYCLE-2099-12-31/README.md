# EXAMPLE CYCLE — 2099-12-31

> **THIS IS A FULLY SYNTHETIC CYCLE.** All actors, CVEs, companies, malware,
> dates, and findings below are **fabricated** for the sole purpose of showing
> the artifact shapes the vault produces.
>
> **DO NOT use any content in this directory as real intelligence.** It is a
> shape demonstration only. Delete or `.gitignore` this directory before going
> live with production data.

## What this example shows

A single (fake) cycle on the fictitious date 2099-12-31. Six artifact types
are demonstrated:

| File | Shape |
|---|---|
| `EXAMPLE-DOSSIER-2099-12-31.md` | 28-section BLUF dossier |
| `EXAMPLE-CYCLE-DELTA.md` | inter-cycle delta brief |
| `EXAMPLE-ADVISORY-INGESTION.md` | per-advisory ingest note |
| `EXAMPLE-STRATEGIC-MEMO-SEED.md` | SEED memo (thesis + invalidation) |
| `EXAMPLE-CAMPAIGN-CARD.md` | promoted campaign card |
| `EXAMPLE-THREAT-ACTOR-PROFILE.md` | actor profile |

## Cast of fabricated entities

| Entity | Fake identifier |
|---|---|
| Victim org | Acme Insurance Inc. |
| Sector | example insurance (synthetic) |
| Threat actor | ACTOR-EXAMPLE-1 ("Example Bears") |
| Secondary actor | ACTOR-EXAMPLE-2 ("Example Crab") |
| Malware family | MAL-EXAMPLESTEAL |
| CVE | CVE-2099-99999 |
| Campaign | CAMP-2099-001 |
| Key assumption | KA-EXAMPLE-1 |
| Operators referenced | Operator A, Analyst B, Analyst C |

## Reading order

1. `EXAMPLE-ADVISORY-INGESTION.md` — single-source ingest (the atomic unit)
2. `EXAMPLE-DOSSIER-2099-12-31.md` — full cycle output
3. `EXAMPLE-CYCLE-DELTA.md` — what changed since prior cycle
4. `EXAMPLE-CAMPAIGN-CARD.md` — pattern promoted to campaign
5. `EXAMPLE-THREAT-ACTOR-PROFILE.md` — durable library entry
6. `EXAMPLE-STRATEGIC-MEMO-SEED.md` — longer-form analytic seed

## Why these shapes

Each artifact answers a different question at a different latency:

- **Advisory** — "what new thing landed on the wire?" (minutes)
- **Dossier** — "what is the cycle picture?" (cycle boundary)
- **Cycle delta** — "what changed?" (between cycles)
- **Campaign card** — "what pattern have we promoted?" (multi-cycle)
- **Actor profile** — "what do we durably know about this actor?" (months)
- **SEED memo** — "what thesis are we developing?" (quarter)
