# SPDX-License-Identifier: MIT
# Copyright (c) 2026 omniscient-vault contributors
"""
cti-feed-api — Priority-Intelligence-Requirement (PIR) aware scoring wrapper
over Miniflux's REST API.

Architecture:
    Miniflux <- /v1/entries -> cti-feed-api (PIR scoring) -> JSON snapshots
                                                     |
                                                     +-> /feeds/refresh-blocked
                                                         -> universal-ingest
                                                            /rss-bridge for
                                                            WAF-blocked feeds

PIR model (operator-customizable — edit PIR_KEYWORDS and PIR_WEIGHTS below):
    PIR-1   external-perimeter / VPN / edge
    PIR-2   identity / cloud / SaaS
    PIR-3   ransomware / extortion
    PIR-4   nation-state / geopolitical
    PIR-5   defensive evasion / EDR bypass
    PIR-6   initial-access brokers / infostealers / credential markets
    PIR-7   regulatory / disclosure / compliance

Scoring formula (see methodology/SCORING-METHODOLOGY.md for full derivation):

    pir_weight    = sum(PIR_WEIGHTS[p] for p in matched_pirs)
    base          = pir_weight + (0.20 if sector_match else 0.10)
    base         *= 1.50 if org_stack_match and matched_pirs else 1.00   # multiplicative
    base         *= 1.30 if active_exploit else 1.00                     # multiplicative
    base         *= 0.85 if newsletter_pattern else 1.00                 # commemorative decay
    base         *= acquisition_multiplier(entry)                        # primary=1.00, lone-secondary=0.85, 2-source-secondary=0.92
    priority      = "P1" if base >= 0.75 else ("P2" if base >= 0.45 else "P3")
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import datetime, timedelta, timezone
from typing import Any

import feedparser  # type: ignore[import-untyped]
import httpx
from fastapi import FastAPI, HTTPException, Query

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------
MINIFLUX_URL = os.environ["MINIFLUX_URL"]
MINIFLUX_API_KEY = os.environ.get("MINIFLUX_API_KEY", "")
UNIVERSAL_INGEST_URL = os.environ.get("UNIVERSAL_INGEST_URL", "http://universal-ingest:8201")
OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "/data")
SNAPSHOT_DIR = os.environ.get("SNAPSHOT_DIR", "/data/snapshots")
RECOVERED_DIR = os.path.join(OUTPUT_DIR, "recovered")
SECTOR_PRESET = os.environ.get("SECTOR_PRESET", "financial").lower()

os.makedirs(SNAPSHOT_DIR, exist_ok=True)
os.makedirs(RECOVERED_DIR, exist_ok=True)

app = FastAPI(title="omniscient-vault cti-feed-api", version="1.0.0")


def client() -> httpx.AsyncClient:
    """Lazy Miniflux client — picks up rotated MINIFLUX_API_KEY without restart."""
    return httpx.AsyncClient(
        base_url=MINIFLUX_URL,
        headers={"X-Auth-Token": os.environ.get("MINIFLUX_API_KEY", MINIFLUX_API_KEY)},
        timeout=30.0,
    )


# =============================================================================
# PIR keyword model — CUSTOMIZE for your collection plan.
# =============================================================================
# These keyword sets are intentionally generic. The expectation is that every
# operator forks this and rewrites these lists to reflect their PIRs.
# See methodology/SCORING-METHODOLOGY.md for the full rationale.
# =============================================================================

PIR_KEYWORDS: dict[str, list[str]] = {
    "PIR-1": [
        "vpn", "sslvpn", "perimeter", "edge device", "firewall",
        "fortinet", "palo alto", "pan-os", "prisma", "globalprotect",
        "ivanti", "citrix", "netscaler", "f5", "f5 big-ip",
        "juniper", "srx", "cisco", "akamai", "imperva", "cloudflare",
    ],
    "PIR-2": [
        "azure", "entra", "aad", "okta", "saml", "oauth", "identity",
        "m365", "office 365", "graph api", "managed identity", "workload identity",
        "conditional access", "ad fs", "adfs", "ping identity", "sso",
        "aws", "aks", "ibm cloud", "github", "salesforce", "snaplogic",
        "workday", "microsoft sentinel", "mcp", "agentic", "ai agent",
        "permission chain", "portkey",
    ],
    "PIR-3": [
        "ransomware", "ransom", "extortion",
        "lockbit", "blackbasta", "akira", "qilin", "ransomhub",
        "dragonforce", "alphv", "blacksuit", "play ransomware",
        "medusa", "8base", "silent ransom group", "silent ransom",
        "chaos ransomware", "false-flag ransomware",
    ],
    "PIR-4": [
        "apt29", "apt28", "apt33", "apt34",
        "midnight blizzard", "scattered spider",
        "lazarus", "kimsuky", "muddywater",
        "volt typhoon", "salt typhoon",
        "iran-nexus", "iran-linked", "iranian state-sponsored",
        "state-sponsored", "nation-state",
    ],
    "PIR-5": [
        "edr", "xdr", "evasion", "byovd", "lolbins", "tamper",
        "falcon", "crowdstrike", "defender", "sentinelone",
        "carbon black", "trellix", "amsi", "edr bypass",
        "cobalt strike", "havoc", "sliver", "mythic",
    ],
    "PIR-6": [
        "initial access broker", "iab", "credential market",
        "stealer", "infostealer",
        # Note: 2025/2026 stealer landscape — keep deprecated families for
        # retrospective tagging, but bias scoring toward current successors.
        "vidar", "vidar 2.0", "stealc", "stealc v2", "acreed", "meduza",
        "rhadamanthys", "redline",
    ],
    "PIR-7": [
        "sec 8-k", "cyber disclosure rule", "occ", "glba", "pci dss",
        "ny dfs", "regulation", "compliance", "disclosure",
        "reg s-p", "reg s-id", "ofac", "finra", "erisa", "hipaa",
        "cisa kev", "digital kyc",
    ],
}

PIR_WEIGHTS: dict[str, float] = {
    "PIR-1": 0.20, "PIR-2": 0.20,
    "PIR-3": 0.15, "PIR-4": 0.15,
    "PIR-5": 0.10, "PIR-6": 0.10, "PIR-7": 0.10,
}

# -----------------------------------------------------------------------------
# Org-stack keywords — CUSTOMIZE: add your org's tech stack (vendor names,
# internal product names). Items that match BOTH a PIR AND an org-stack keyword
# get a 1.5x multiplier — they are direct threats to systems you actually run.
# See methodology/SCORING-METHODOLOGY.md.
# -----------------------------------------------------------------------------
ORG_STACK_KEYWORDS: list[str] = [
    # Empty by default. Examples (uncomment + edit):
    # "azure", "entra", "okta", "m365", "salesforce", "workday",
    # "pan-os", "fortinet", "crowdstrike", "snowflake", "github",
    # "<internal-product-name-1>", "<internal-product-name-2>",
]

# -----------------------------------------------------------------------------
# Sector keyword presets — pick one via SECTOR_PRESET env var, or extend.
# Tier-A keywords are strict (direct match -> sector_match=True).
# Tier-B keywords are loose (require co-occurrence with another signal).
# This two-tier model reduces false positives on broad terms like "investment".
# -----------------------------------------------------------------------------
SECTOR_PRESETS: dict[str, dict[str, list[str]]] = {
    "financial": {
        "tier_a": [
            "financial services", "banking sector", "retirement plan",
            "401(k)", "ira account", "rmd", "annuity", "pension fund",
            "wealth management", "broker-dealer", "ria", "financial advisor",
            "insurance carrier", "credit union",
        ],
        "tier_b": ["bank", "investment", "fintech", "fortune 500", "trading"],
    },
    "healthcare": {
        "tier_a": [
            "hospital", "health system", "ehr", "epic emr", "cerner",
            "hipaa", "phi", "medical device", "telehealth",
            "health insurance", "payer", "provider network",
        ],
        "tier_b": ["clinical", "patient data", "pharma", "medicare"],
    },
    "defense": {
        "tier_a": [
            "defense industrial base", "dib", "cmmc", "dod",
            "controlled unclassified", "cui", "itar", "ear",
            "classified network", "siprnet", "jwics",
        ],
        "tier_b": ["military", "weapons", "aerospace", "contractor"],
    },
    "tech": {
        "tier_a": [
            "saas", "paas", "iaas", "kubernetes cluster",
            "container registry", "ci/cd pipeline", "source code leak",
            "supply chain attack", "package registry",
        ],
        "tier_b": ["tech sector", "startup", "open source", "library"],
    },
    "manufacturing": {
        "tier_a": [
            "ics", "ot network", "scada", "plc",
            "operational technology", "industrial control",
            "manufacturing plant", "production line", "robotics",
        ],
        "tier_b": ["factory", "supply chain", "automotive", "chemical"],
    },
}

# Active-exploitation indicators — trigger a 1.3x multiplier per audit R2.
ACTIVE_EXPLOIT_INDICATORS: list[str] = [
    "actively exploited", "in-the-wild", "in the wild",
    "0-day", "zero-day exploited", "zero day exploited",
    "kev added", "cisa kev", "exploitation observed",
    "exploited in attacks", "weaponized",
]

# Newsletter / commemorative-day URL/title patterns — 0.85x decay per audit R3.
NEWSLETTER_DECAY_PATTERNS: list[str] = [
    "/newsletter/", "/weekly/", "/this-week/", "/digest/", "/roundup/",
    "/week-in-review/", "/awareness-day/",
    "world password day", "weekly recap",
    "top stories of the week", "this week's top",
]

# Operator-curated list of high-reliability "primary" feed IDs.
# Edit /data/primary-feed-ids.json (one int per line OR a JSON array) to populate.
# When entry.feed_id is in this set, no acquisition penalty is applied.
def _load_primary_feed_ids() -> set[int]:
    p = os.path.join(OUTPUT_DIR, "primary-feed-ids.json")
    if not os.path.exists(p):
        return set()
    try:
        with open(p) as f:
            data = json.load(f)
        if isinstance(data, list):
            return {int(x) for x in data}
    except (OSError, ValueError, TypeError):
        return set()
    return set()


PRIMARY_FEED_IDS: set[int] = _load_primary_feed_ids()


def _active_sector_keywords() -> tuple[list[str], list[str]]:
    """Return (tier_a, tier_b) keyword lists for the configured sector preset."""
    preset = SECTOR_PRESETS.get(SECTOR_PRESET, SECTOR_PRESETS["financial"])
    return preset["tier_a"], preset["tier_b"]


# =============================================================================
# Scoring
# =============================================================================
def _matches_any(text: str, keywords: list[str]) -> bool:
    return any(kw in text for kw in keywords)


def _newsletter_decay(entry: dict[str, Any]) -> bool:
    blob = (entry.get("url", "") + " " + entry.get("title", "")).lower()
    return any(p in blob for p in NEWSLETTER_DECAY_PATTERNS)


def _acquisition_multiplier(entry: dict[str, Any], corroborators: int = 1) -> float:
    """Apply primary/secondary acquisition penalty.

    Primary feed -> 1.00 (no penalty).
    Secondary feed, lone source -> 0.85.
    Secondary feed, 2+ sources in window -> 0.92.
    """
    feed_id = entry.get("feed_id")
    if feed_id is not None and int(feed_id) in PRIMARY_FEED_IDS:
        return 1.00
    if corroborators <= 1:
        return 0.85
    return 0.92


def score_entry(entry: dict[str, Any], corroborators: int = 1) -> dict[str, Any]:
    """Score a single Miniflux entry against the configured PIR model.

    Args:
        entry: raw Miniflux entry dict (must contain title, content, url, feed_id).
        corroborators: count of distinct feeds reporting the same entity in the
            scoring window. Used for the acquisition multiplier. Default 1
            (treat as lone source — most conservative).

    Returns:
        dict with keys: pirs, score, priority, org_stack_match, sector_match,
        active_exploit, newsletter_decay, acquisition_multiplier.
    """
    text = (entry.get("title", "") + " " + entry.get("content", "")).lower()
    matched_pirs = [pir for pir, kws in PIR_KEYWORDS.items() if _matches_any(text, kws)]

    tier_a, tier_b = _active_sector_keywords()
    sector_a = _matches_any(text, tier_a)
    sector_b = _matches_any(text, tier_b)
    # Tier-B alone only qualifies if it co-occurs with another signal (PIR hit
    # or a Tier-A keyword). This eliminates incidental "investment"/"trading" FPs.
    sector_match = sector_a or (sector_b and (len(matched_pirs) >= 2 or sector_a))

    org_stack = bool(ORG_STACK_KEYWORDS) and _matches_any(text, ORG_STACK_KEYWORDS)
    active_exploit = _matches_any(text, ACTIVE_EXPLOIT_INDICATORS)
    newsletter = _newsletter_decay(entry)

    pir_weight = sum(PIR_WEIGHTS.get(p, 0.0) for p in matched_pirs)
    base = pir_weight + (0.20 if sector_match else 0.10)

    # Audit-C R2: multiplicative, not additive.
    if org_stack and matched_pirs:
        base *= 1.50
    if active_exploit:
        base *= 1.30

    # Audit-C R3: roundup decay + acquisition penalty.
    if newsletter:
        base *= 0.85
    acq_mult = _acquisition_multiplier(entry, corroborators)
    base *= acq_mult

    priority = "P1" if base >= 0.75 else ("P2" if base >= 0.45 else "P3")

    return {
        "pirs": matched_pirs,
        "score": round(base, 3),
        "priority": priority,
        "org_stack_match": org_stack,
        "sector_match": sector_match,
        "active_exploit": active_exploit,
        "newsletter_decay": newsletter,
        "acquisition_multiplier": acq_mult,
    }


def normalize_entry(e: dict[str, Any]) -> dict[str, Any]:
    """Convert a Miniflux entry into the canonical snapshot shape."""
    feed = e.get("feed", {}) or {}
    out: dict[str, Any] = {
        "category": (feed.get("category") or {}).get("title", "uncategorized"),
        "title": e.get("title", ""),
        "author": feed.get("title", ""),
        "date": e.get("published_at", ""),
        "date_day": (e.get("published_at", "") or "")[:10],
        "url": e.get("url", ""),
        "keywords": ",".join(e.get("tags", []) or []) or feed.get("title", ""),
        "summary": (e.get("content", "") or "")[:5000],
        "id": e.get("id"),
        "feed_id": e.get("feed_id"),
    }
    out["scoring"] = score_entry(e)
    return out


# =============================================================================
# Endpoints
# =============================================================================
@app.get("/healthz")
async def health() -> dict[str, Any]:
    try:
        async with client() as c:
            r = await c.get("/v1/me")
            r.raise_for_status()
            user = r.json()
        return {
            "status": "ok",
            "miniflux": "connected",
            "user": user.get("username"),
            "sector_preset": SECTOR_PRESET,
            "org_stack_configured": bool(ORG_STACK_KEYWORDS),
            "primary_feed_ids_loaded": len(PRIMARY_FEED_IDS),
        }
    except Exception as ex:
        raise HTTPException(503, f"Miniflux unreachable: {ex}") from ex


@app.get("/cycle/last-24h")
async def cycle_last_24h(
    min_priority: str = Query("P3", pattern="^(P1|P2|P3)$"),
    pir: str | None = None,
    limit: int = Query(1000, le=5000),
) -> list[dict[str, Any]]:
    """Scored + filtered JSON of entries published in the last 24h."""
    since_ts = int((datetime.now(timezone.utc) - timedelta(hours=24)).timestamp())
    async with client() as c:
        r = await c.get(
            "/v1/entries",
            params={
                "published_after": since_ts,
                "limit": limit,
                "order": "published_at",
                "direction": "desc",
            },
        )
        r.raise_for_status()
        entries = [normalize_entry(e) for e in r.json().get("entries", [])]
    pri_order = {"P1": 3, "P2": 2, "P3": 1}
    min_pri = pri_order[min_priority]
    entries = [e for e in entries if pri_order[e["scoring"]["priority"]] >= min_pri]
    if pir:
        entries = [e for e in entries if pir in e["scoring"]["pirs"]]
    return entries


@app.get("/cycle/snapshot/{cycle}")
async def cycle_snapshot(cycle: str) -> dict[str, Any]:
    """Snapshot the last-24h cycle to disk."""
    if cycle not in ("am", "pm", "full"):
        raise HTTPException(400, "cycle must be one of am|pm|full")
    entries = await cycle_last_24h(min_priority="P3", limit=5000)
    today = datetime.now().strftime("%Y-%m-%d")
    fname = f"feed-data-{today}-{cycle}.json"
    path = os.path.join(SNAPSHOT_DIR, fname)
    with open(path, "w") as f:
        json.dump(entries, f, indent=2, default=str)
    p1 = sum(1 for e in entries if e["scoring"]["priority"] == "P1")
    p2 = sum(1 for e in entries if e["scoring"]["priority"] == "P2")
    return {"snapshot": path, "count": len(entries), "p1": p1, "p2": p2}


@app.get("/cycle/snapshot/by-day/{day}")
async def cycle_snapshot_by_day(day: str) -> dict[str, Any]:
    """Snapshot a specific UTC day (YYYY-MM-DD)."""
    try:
        start = datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError as exc:
        raise HTTPException(400, "day must be YYYY-MM-DD") from exc
    end = start + timedelta(days=1)
    async with client() as c:
        r = await c.get(
            "/v1/entries",
            params={
                "published_after": int(start.timestamp()),
                "published_before": int(end.timestamp()),
                "limit": 5000,
                "order": "published_at",
                "direction": "desc",
            },
        )
        r.raise_for_status()
        entries = [normalize_entry(e) for e in r.json().get("entries", [])]
    fname = f"feed-data-{day}-full.json"
    path = os.path.join(SNAPSHOT_DIR, fname)
    with open(path, "w") as f:
        json.dump(entries, f, indent=2, default=str)
    p1 = sum(1 for e in entries if e["scoring"]["priority"] == "P1")
    p2 = sum(1 for e in entries if e["scoring"]["priority"] == "P2")
    return {"snapshot": path, "day": day, "count": len(entries), "p1": p1, "p2": p2}


@app.get("/cycle/snapshot/backfill/{start_day}/{end_day}")
async def cycle_snapshot_backfill(start_day: str, end_day: str) -> dict[str, Any]:
    """Snapshot an inclusive UTC day range (one snapshot per day)."""
    try:
        sd = datetime.strptime(start_day, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        ed = datetime.strptime(end_day, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError as exc:
        raise HTTPException(400, "days must be YYYY-MM-DD") from exc
    if ed < sd:
        raise HTTPException(400, "end_day must be >= start_day")
    out = []
    cur = sd
    while cur <= ed:
        out.append(await cycle_snapshot_by_day(cur.strftime("%Y-%m-%d")))
        cur += timedelta(days=1)
    return {
        "backfill_range": f"{start_day} -> {end_day}",
        "snapshots": out,
        "total_days": len(out),
        "total_entries": sum(s["count"] for s in out),
        "total_p1": sum(s["p1"] for s in out),
        "total_p2": sum(s["p2"] for s in out),
    }


@app.get("/search")
async def search(
    q: str = Query(..., min_length=2),
    limit: int = Query(100, le=500),
    pir: str | None = None,
) -> list[dict[str, Any]]:
    """Full-text search across all feed entries."""
    async with client() as c:
        r = await c.get(
            "/v1/entries",
            params={
                "search": q, "limit": limit,
                "order": "published_at", "direction": "desc",
            },
        )
        r.raise_for_status()
        entries = [normalize_entry(e) for e in r.json().get("entries", [])]
    if pir:
        entries = [e for e in entries if pir in e["scoring"]["pirs"]]
    return entries


@app.get("/delta")
async def delta(since: str = Query(..., description="ISO 8601 timestamp")) -> list[dict[str, Any]]:
    """Incremental fetch: entries newer than `since`."""
    try:
        ts = datetime.fromisoformat(since.replace("Z", "+00:00"))
    except ValueError as exc:
        raise HTTPException(400, "Bad timestamp; use ISO 8601 (e.g., 2026-04-25T08:00:00Z)") from exc
    async with client() as c:
        r = await c.get(
            "/v1/entries",
            params={
                "published_after": int(ts.timestamp()), "limit": 5000,
                "order": "published_at", "direction": "desc",
            },
        )
        r.raise_for_status()
        return [normalize_entry(e) for e in r.json().get("entries", [])]


@app.get("/feeds/health")
async def feeds_health() -> list[dict[str, Any]]:
    """Per-feed health: parse-error counts, disabled flag, last check."""
    async with client() as c:
        r = await c.get("/v1/feeds")
        r.raise_for_status()
        feeds = r.json()
    return [
        {
            "id": f["id"], "title": f["title"],
            "category": (f.get("category") or {}).get("title"),
            "last_check": f.get("checked_at"),
            "parsing_error_count": f.get("parsing_error_count", 0),
            "feed_url": f["feed_url"], "site_url": f.get("site_url"),
            "disabled": f.get("disabled", False),
        }
        for f in feeds
    ]


@app.get("/pirs/coverage")
async def pirs_coverage() -> dict[str, Any]:
    """7-day rolling PIR coverage — how many entries answer each PIR."""
    since = int((datetime.now(timezone.utc) - timedelta(days=7)).timestamp())
    async with client() as c:
        r = await c.get("/v1/entries", params={"published_after": since, "limit": 5000})
        r.raise_for_status()
        entries = [normalize_entry(e) for e in r.json().get("entries", [])]
    coverage = {pir: 0 for pir in PIR_KEYWORDS}
    for e in entries:
        for pir in e["scoring"]["pirs"]:
            coverage[pir] += 1
    return {"period": "7d", "total_entries": len(entries), "coverage": coverage}


@app.post("/import-opml")
async def import_opml(
    opml_path: str = Query("/data/omniscient-cti-feeds.opml"),
) -> dict[str, Any]:
    """Import an OPML file into Miniflux. Path is relative to the container."""
    if not os.path.exists(opml_path):
        raise HTTPException(404, f"OPML not found: {opml_path}")
    with open(opml_path, "rb") as f:
        opml_bytes = f.read()
    async with client() as c:
        r = await c.post(
            "/v1/import",
            content=opml_bytes,
            headers={"Content-Type": "application/xml"},
        )
        if r.status_code not in (201, 204):
            raise HTTPException(r.status_code, r.text)
    return {"imported": opml_path, "size_bytes": len(opml_bytes), "status": "ok"}


# =============================================================================
# /feeds/refresh-blocked — closes the universal-ingest integration gap
# (per audit D). For each Miniflux feed currently failing, route the fetch
# through universal-ingest /rss-bridge, parse the RSS, and either upsert
# entries back into Miniflux or write a recovered-snapshot JSON for the
# downstream BLUF generator.
# =============================================================================
def _entry_hash(title: str, url: str) -> str:
    blob = f"{(title or '').strip().lower()}|{(url or '').strip().lower()}"
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


@app.post("/feeds/refresh-blocked")
async def refresh_blocked_feeds(
    force_tier: str = Query("auto", pattern="^(auto|1|2|3|4)$"),
    min_error_count: int = Query(1, ge=0),
) -> dict[str, Any]:
    """Re-fetch every Miniflux feed with parsing_error_count >= threshold
    via universal-ingest, parse the RSS, and write recovered snapshots.

    This is the missing wire between Miniflux (which has no Cloudflare / JS /
    Tor capability) and universal-ingest (which has all three). Schedule it
    every poll cycle alongside cycle/snapshot.
    """
    async with client() as c:
        r = await c.get("/v1/feeds")
        r.raise_for_status()
        feeds = r.json()

    targets = [
        f for f in feeds
        if f.get("parsing_error_count", 0) >= min_error_count or f.get("disabled")
    ]

    results: list[dict[str, Any]] = []
    async with httpx.AsyncClient(timeout=180.0) as ic:
        for f in targets:
            feed_id = f["id"]
            feed_url = f["feed_url"]
            try:
                ir = await ic.post(
                    f"{UNIVERSAL_INGEST_URL}/ingest",
                    json={"url": feed_url, "tier": force_tier},
                )
                ir.raise_for_status()
                payload = ir.json()
                tier_used = payload.get("tier_used")
                # Prefer the rss-bridge unwrap if FlareSolverr was used
                xml_body = payload.get("html") or ""
                # FlareSolverr wraps XML responses inside <pre>...</pre>
                m = re.search(r"<pre[^>]*>(.*?)</pre>", xml_body, flags=re.DOTALL)
                if m:
                    import html as _html
                    xml_body = _html.unescape(m.group(1))
                parsed = feedparser.parse(xml_body)
                items = parsed.entries or []
                snapshot = {
                    "feed_id": feed_id,
                    "feed_url": feed_url,
                    "title": f.get("title"),
                    "fetched_at": datetime.now(timezone.utc).isoformat(),
                    "tier_used": tier_used,
                    "entry_count": len(items),
                    "entries": [
                        {
                            "hash": _entry_hash(it.get("title", ""), it.get("link", "")),
                            "title": it.get("title", ""),
                            "link": it.get("link", ""),
                            "published": it.get("published", ""),
                            "summary": it.get("summary", "")[:5000],
                        }
                        for it in items
                    ],
                }
                snap_path = os.path.join(RECOVERED_DIR, f"feed-{feed_id}.json")
                with open(snap_path, "w") as fh:
                    json.dump(snapshot, fh, indent=2, default=str)
                results.append({
                    "feed_id": feed_id, "title": f.get("title"),
                    "tier_used": tier_used, "entries": len(items),
                    "snapshot": snap_path, "ok": True,
                })
            except Exception as exc:  # noqa: BLE001 — surface to operator
                results.append({
                    "feed_id": feed_id, "title": f.get("title"),
                    "error": f"{type(exc).__name__}: {exc}", "ok": False,
                })
    ok = sum(1 for r in results if r.get("ok"))
    return {
        "targeted": len(targets), "succeeded": ok,
        "failed": len(results) - ok, "results": results,
    }
