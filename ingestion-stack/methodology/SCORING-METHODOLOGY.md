# Scoring Methodology

This document explains the `cti-feed-api` scoring engine and walks through how to customize it for your collection plan.

## TL;DR

For any incoming feed entry, the scoring engine produces a number in roughly `[0.10, 1.95]` and a priority bucket (`P1` >= 0.75, `P2` >= 0.45, `P3` < 0.45). The number is meant to be a *triage hint* — your analyst still decides what is actually important. The goal is to make sure P1 catches the things you cannot afford to miss and P3 is genuinely safe to skim.

## Formula

```
matched_pirs   = [pir for pir in PIR_KEYWORDS if any keyword hits the entry text]
pir_weight     = sum(PIR_WEIGHTS[p] for p in matched_pirs)         # 0.00 .. 1.00
base           = pir_weight + (0.20 if sector_match else 0.10)

if org_stack_match and matched_pirs:    base *= 1.50               # direct-stack threat
if active_exploit:                      base *= 1.30               # weaponized in the wild
if newsletter_decay:                    base *= 0.85               # roundup / commemorative
base *= acquisition_multiplier(entry)                              # primary 1.00 / lone-sec 0.85 / 2-sec 0.92

priority = "P1" if base >= 0.75 else "P2" if base >= 0.45 else "P3"
```

## Why multiplicative for `org_stack` and `active_exploit`

An earlier version added `+0.10` for an org-stack match and `+0.30` for active exploitation. The problem: a vendor newsletter that touched 5 PIRs could score 1.05 (P1 anchor) while a *zero-day actively exploited against a vendor you actually run* would only score 0.75 (P1 floor). Inverting the rank order is the worst possible failure mode for a triage tool.

Switching to multipliers fixes that:

* Vendor newsletter, 5 PIRs, no org match, no exploit: `1.00 + 0.10 = 1.10` -- but `newsletter_decay` knocks it to `0.94`.
* Zero-day on org stack, 4 PIRs, active exploit: `0.65 + 0.10 = 0.75`, then `* 1.50 * 1.30 = 1.46`.

The zero-day now beats the newsletter by 0.5 -- which matches operator judgment.

## Customization

### 1. PIR keywords (`PIR_KEYWORDS` in `app.py`)

PIRs are *your* intelligence requirements. The defaults are a generic CTI starter set covering:

| PIR    | Theme                                                  |
| ------ | ------------------------------------------------------ |
| PIR-1  | External perimeter / VPN / edge appliances             |
| PIR-2  | Identity / cloud / SaaS / agentic-AI governance        |
| PIR-3  | Ransomware / extortion crews                           |
| PIR-4  | Nation-state / geopolitical                            |
| PIR-5  | Defensive evasion / EDR bypass                         |
| PIR-6  | Initial-access brokers / stealers / credential markets |
| PIR-7  | Regulatory / disclosure / compliance                   |

Replace, rename, or add PIRs. Re-weight via `PIR_WEIGHTS` (must sum to roughly 1.00 if you want the upper bound to be 1.00 before multipliers).

### 2. Org-stack keywords (`ORG_STACK_KEYWORDS`)

**Empty by default.** Add the vendor names and internal product names that, if compromised, would directly impact your environment. Examples:

```python
ORG_STACK_KEYWORDS = [
    "azure", "entra", "okta", "m365", "salesforce", "workday",
    "pan-os", "fortinet", "crowdstrike", "snowflake", "github",
    # ... your internal product names too
]
```

A match here, combined with at least one PIR hit, triggers the 1.5x multiplier. Without this list populated, the stack just runs the PIR baseline.

### 3. Sector preset (`SECTOR_PRESET` env var + `SECTOR_PRESETS` dict)

Five presets ship out of the box: `financial`, `healthcare`, `defense`, `tech`, `manufacturing`. Each uses a two-tier match:

* **Tier-A** keywords are strict (`bank` only as part of `banking sector`, `retirement plan`, `pension fund`, etc.).
* **Tier-B** keywords are loose (`investment`, `trading`, `fintech`) and only count if they co-occur with another signal.

This two-tier model exists because earlier single-list versions hit ~35% false-positive rates on broad terms. Fork the dict to add presets or refine word lists.

### 4. Active-exploit indicators (`ACTIVE_EXPLOIT_INDICATORS`)

Phrases that, if they appear in title or body, trigger the 1.3x multiplier. The default list covers KEV add-events, "actively exploited", "in-the-wild", weaponization callouts, etc.

### 5. Newsletter decay (`NEWSLETTER_DECAY_PATTERNS`)

URL path fragments and title fragments that mark a piece as a category roundup or commemorative-day post. These trigger the 0.85x decay so that "World Password Day 2026" doesn't anchor your daily brief.

### 6. Primary feed IDs (`/data/primary-feed-ids.json`)

Drop a JSON array of Miniflux `feed_id` values you consider primary sources (vendor research blogs, CERT advisories, well-known incident reporters). Entries from these feeds escape the secondary-acquisition penalty. Entries from any other feed pay a 0.85x (lone source) or 0.92x (>=2 corroborators) penalty.

Format:

```json
[3, 16, 88, 92, 113, 304, 308, 329, 343, 7, 22, 41]
```

This is the cleanest way to encode the difference between "Krebs reported it" and "some aggregator reposted Krebs".

## Tuning loop

1. Snapshot 14 days of cycles with the default keywords.
2. Pull every P1 item and ask: "would I have escalated this if it had been the only item I saw?"
3. For each "no", figure out which keyword fired and either drop it or move it to a different PIR.
4. For each P3 you wish had been P1/P2, add the missing keyword to the relevant PIR or add the vendor to `ORG_STACK_KEYWORDS`.
5. Repeat monthly. Treat your keyword set as code -- version-control it, code-review changes.

## Known limitations

* No entity extraction (CVE IDs, APT names, malware families are matched as strings, not normalized entities). Acceptable for triage; not acceptable as your only signal.
* Corroboration count is currently passed as a parameter to `score_entry()` but the API endpoints don't yet calculate it -- the placeholder defaults to `1` (lone source). A future revision should run a 24h sliding-window dedup pass before scoring.
* No freshness decay. Older items are not penalized purely on age.

See the source: `cti-feed-api/app.py` -- `score_entry()` is the single function that holds the whole policy. Modify in place.
