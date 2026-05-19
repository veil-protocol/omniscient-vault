# SPDX-License-Identifier: MIT
# Copyright (c) 2026 omniscient-vault contributors
"""
universal-ingest — single-endpoint broker that auto-escalates URL fetches
across four tiers:

    Tier 1: curl + browser UA  (httpx, with optional SOCKS5/Tor)
    Tier 2: FlareSolverr       (Cloudflare / WAF challenge bypass)
    Tier 3: browserless        (headless Chromium for JS-heavy SPAs)
    Tier 4: Tor                (Tier 1 forced through SOCKS5; .onion routing)

Endpoints:
    POST /ingest                 single URL, auto or forced tier
    POST /ingest/batch           multi-URL, concurrent (semaphore-bounded)
    GET  /rss-bridge?url=...     fetches RSS via FlareSolverr and returns raw XML;
                                  consume directly from Miniflux as the feed_url
    GET  /healthz                FlareSolverr + browserless + redis probe
    GET  /cache/stats            cache key count + hostlock count
    DELETE /cache                flush ingest:* keys

Auto-tier decision tree:
    .onion host                -> Tier 4
    render_js=true             -> Tier 3 (direct)
    else                       -> Tier 1
        -> if WAF/Cloudflare signals -> Tier 2 (fallback Tier 3)
        -> if JS-render signals      -> Tier 3
"""
from __future__ import annotations

import asyncio
import hashlib
import html as _html
import json
import os
import re
import time
from datetime import datetime, timezone
from typing import Literal, Optional
from urllib.parse import urlparse

import httpx
import redis.asyncio as redis_aio
from fastapi import Body, FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse, Response

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------
FLARESOLVERR_URL = os.environ["FLARESOLVERR_URL"]
BROWSERLESS_URL = os.environ["BROWSERLESS_URL"]
BROWSERLESS_TOKEN = os.environ["BROWSERLESS_TOKEN"]
TOR_SOCKS_URL = os.environ.get("TOR_SOCKS_URL", "")
REDIS_URL = os.environ["REDIS_URL"]
DEFAULT_UA = os.environ.get(
    "DEFAULT_USER_AGENT",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36",
)
RATE_LIMIT_SECONDS = int(os.environ.get("RATE_LIMIT_PER_HOST_SECONDS", "30"))
CACHE_TTL = int(os.environ.get("CACHE_TTL_SECONDS", "600"))
MAX_CONCURRENT = int(os.environ.get("MAX_CONCURRENT", "5"))

app = FastAPI(title="omniscient-vault universal-ingest", version="1.0.0")
_sema = asyncio.Semaphore(MAX_CONCURRENT)
_redis = redis_aio.from_url(REDIS_URL, decode_responses=True)

# -----------------------------------------------------------------------------
# Signature lists
# -----------------------------------------------------------------------------
# Cloudflare + generic WAF challenge signatures (audit-D R5: expanded beyond CF).
WAF_SIGNALS: list[str] = [
    # Cloudflare
    "Cloudflare", "cf-ray", "cf-chl-bypass", "Just a moment",
    "Checking your browser", "Performing security verification",
    "Enable JavaScript and cookies", "Attention Required", "challenge-platform",
    # Akamai
    "Reference #", "ak_bmsc", "_abck",
    # Sucuri
    "Sucuri WebSite Firewall",
    # Imperva / Incapsula
    "Imperva Incapsula", "/_Incapsula_Resource", "incap_ses_",
    # AWS WAF
    "Request blocked", "AWS WAF",
    # F5 Distributed Cloud
    "Bot Management",
    # Generic CDN denies
    "<title>403 Forbidden</title>",
]

JS_RENDER_SIGNALS: list[str] = [
    "<noscript>", "javascript-required", "Please enable JavaScript",
    'data-react-helmet="true"', '<div id="root"></div>',
    '<div id="app"></div>', '<div id="__next">',
]


# -----------------------------------------------------------------------------
# Utilities
# -----------------------------------------------------------------------------
def _cache_key(url: str) -> str:
    return f"ingest:{hashlib.sha256(url.encode()).hexdigest()[:16]}"


def _host_of(url: str) -> str:
    return (urlparse(url).hostname or "unknown").lower()


def _host_lock_key(host: str) -> str:
    return f"hostlock:{host}"


def _needs_js_render(html: str) -> bool:
    return any(sig in html for sig in JS_RENDER_SIGNALS) and len(html) < 5000


def _is_waf_blocked(html: str, status: int) -> bool:
    if status in (403, 503):
        return any(sig.lower() in html.lower() for sig in WAF_SIGNALS)
    if status == 200 and "Just a moment" in html and len(html) < 10000:
        return True
    return False


async def _per_host_rate_limit(host: str) -> None:
    key = _host_lock_key(host)
    last = await _redis.get(key)
    now = time.time()
    if last:
        elapsed = now - float(last)
        if elapsed < RATE_LIMIT_SECONDS:
            await asyncio.sleep(RATE_LIMIT_SECONDS - elapsed)
    await _redis.setex(key, RATE_LIMIT_SECONDS * 2, str(now))


def _html_to_text(html: str) -> str:
    text = re.sub(r"<script[^>]*>.*?</script>", " ", html, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<style[^>]*>.*?</style>", " ", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# -----------------------------------------------------------------------------
# Tier implementations
# -----------------------------------------------------------------------------
async def _tier1_fetch(url: str, use_tor: bool = False) -> dict:
    headers = {
        "User-Agent": DEFAULT_UA,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "DNT": "1",
        "Upgrade-Insecure-Requests": "1",
    }
    proxy = TOR_SOCKS_URL if (use_tor and TOR_SOCKS_URL) else None
    async with httpx.AsyncClient(
        follow_redirects=True,
        timeout=30.0,
        proxies=proxy if proxy else None,
    ) as c:
        r = await c.get(url, headers=headers)
        return {
            "tier_used": "1+tor" if use_tor else 1,
            "status": r.status_code,
            "html": r.text,
            "headers": dict(r.headers),
            "cookies": [{"name": k, "value": v} for k, v in r.cookies.items()],
        }


async def _tier2_flaresolverr(url: str) -> dict:
    payload = {"cmd": "request.get", "url": url, "maxTimeout": 60000}
    async with httpx.AsyncClient(timeout=90.0) as c:
        r = await c.post(FLARESOLVERR_URL, json=payload)
        r.raise_for_status()
        data = r.json()
        if data.get("status") != "ok":
            raise HTTPException(502, f"FlareSolverr failed: {data.get('message')}")
        sol = data["solution"]
        return {
            "tier_used": 2,
            "status": sol["status"],
            "html": sol["response"],
            "headers": sol.get("headers", {}),
            "cookies": sol.get("cookies", []),
            "user_agent_used": sol.get("userAgent"),
        }


async def _tier3_browserless(url: str, wait_for: Optional[str] = None) -> dict:
    params = {"token": BROWSERLESS_TOKEN, "stealth": "true"}
    payload: dict = {
        "url": url,
        "gotoOptions": {"waitUntil": "domcontentloaded", "timeout": 45000},
        "rejectResourceTypes": ["image", "media", "font", "stylesheet"],
        "waitForTimeout": 3000,
    }
    if wait_for:
        payload["waitForSelector"] = {"selector": wait_for, "timeout": 30000}
        payload.pop("waitForTimeout", None)
    async with httpx.AsyncClient(timeout=120.0) as c:
        r = await c.post(f"{BROWSERLESS_URL}/content", params=params, json=payload)
        r.raise_for_status()
        return {
            "tier_used": 3,
            "status": 200,
            "html": r.text,
            "headers": dict(r.headers),
            "cookies": [],
        }


# -----------------------------------------------------------------------------
# Core ingest
# -----------------------------------------------------------------------------
async def _do_ingest(
    url: str,
    tier: str = "auto",
    render_js: bool = False,
    wait_for: Optional[str] = None,
    bypass_cache: bool = False,
):
    async with _sema:
        host = _host_of(url)
        is_onion = host.endswith(".onion")
        result: dict = {
            "url": url,
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "host": host,
        }

        ckey = _cache_key(url)
        if not bypass_cache:
            cached = await _redis.get(ckey)
            if cached:
                d = json.loads(cached)
                d["from_cache"] = True
                return d

        await _per_host_rate_limit(host)

        try:
            if tier == "1":
                fetch = await _tier1_fetch(url, use_tor=is_onion)
            elif tier == "2":
                fetch = await _tier2_flaresolverr(url)
            elif tier == "3":
                fetch = await _tier3_browserless(url, wait_for=wait_for)
            elif tier == "4":
                fetch = await _tier1_fetch(url, use_tor=True)
            else:  # auto
                if is_onion:
                    fetch = await _tier1_fetch(url, use_tor=True)
                elif render_js:
                    fetch = await _tier3_browserless(url, wait_for=wait_for)
                else:
                    fetch = await _tier1_fetch(url)
                    if _is_waf_blocked(fetch["html"], fetch["status"]):
                        try:
                            fetch = await _tier2_flaresolverr(url)
                        except HTTPException:
                            fetch = await _tier3_browserless(url, wait_for=wait_for)
                    elif fetch["status"] == 200 and _needs_js_render(fetch["html"]):
                        fetch = await _tier3_browserless(url, wait_for=wait_for)

            fetch["text"] = _html_to_text(fetch["html"])
            fetch["text_length"] = len(fetch["text"])
            result.update(fetch)
            result["from_cache"] = False

            if 200 <= int(fetch.get("status", 0)) < 300:
                await _redis.setex(ckey, CACHE_TTL, json.dumps(result, default=str))

            return result

        except HTTPException:
            raise
        except Exception as e:  # noqa: BLE001
            result["error"] = f"{type(e).__name__}: {e}"
            result["status"] = 0
            return JSONResponse(result, status_code=502)


# -----------------------------------------------------------------------------
# Endpoints
# -----------------------------------------------------------------------------
@app.post("/ingest")
async def ingest(
    url: str = Body(..., embed=True),
    tier: Literal["auto", "1", "2", "3", "4"] = Body("auto", embed=True),
    render_js: bool = Body(False, embed=True),
    wait_for: Optional[str] = Body(None, embed=True),
    bypass_cache: bool = Body(False, embed=True),
):
    """Single-URL ingestion with auto-tier escalation."""
    return await _do_ingest(
        url=url, tier=tier, render_js=render_js,
        wait_for=wait_for, bypass_cache=bypass_cache,
    )


@app.post("/ingest/batch")
async def ingest_batch(
    urls: list[str] = Body(..., embed=True),
    tier: Literal["auto", "1", "2", "3", "4"] = Body("auto", embed=True),
):
    """Batch ingest — concurrent, semaphore-bounded."""
    tasks = [_do_ingest(url=u, tier=tier) for u in urls]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    out: list = []
    for u, r in zip(urls, results):
        if isinstance(r, Exception):
            out.append({"url": u, "error": f"{type(r).__name__}: {r}", "status": 0})
        else:
            out.append(r)
    return out


@app.get("/rss-bridge")
async def rss_bridge(
    url: str = Query(..., description="Upstream RSS/Atom feed URL"),
    tier: Literal["auto", "1", "2", "3", "4"] = Query("2"),
) -> Response:
    """Fetch an RSS/Atom feed via the requested tier and return raw XML.

    Use as a drop-in feed_url for Miniflux when the upstream is WAF-blocked:
        http://universal-ingest:8201/rss-bridge?url=https://example.com/feed/

    FlareSolverr wraps text/xml responses inside `<pre>...</pre>` — this
    endpoint unwraps and HTML-unescapes the body so Miniflux's RSS parser
    receives clean XML.
    """
    if tier == "2":
        fetch = await _tier2_flaresolverr(url)
    else:
        fetch = await _do_ingest(url=url, tier=tier)
        if isinstance(fetch, JSONResponse):
            return Response(
                content=b"<error>upstream fetch failed</error>",
                media_type="application/xml",
                status_code=502,
            )

    body = fetch.get("html", "") or ""
    m = re.search(r"<pre[^>]*>(.*?)</pre>", body, flags=re.DOTALL)
    if m:
        body = _html.unescape(m.group(1))
    return Response(content=body, media_type="application/xml", status_code=200)


@app.get("/healthz")
async def health() -> dict:
    checks: dict = {}
    async with httpx.AsyncClient(timeout=5.0) as c:
        try:
            base = FLARESOLVERR_URL.rsplit("/v1", 1)[0]
            r = await c.get(f"{base}/")
            checks["flaresolverr"] = (
                "ok"
                if r.status_code == 200 and "FlareSolverr" in r.text
                else f"bad ({r.status_code})"
            )
        except Exception as e:  # noqa: BLE001
            checks["flaresolverr"] = f"down: {type(e).__name__}"
        try:
            r = await c.get(f"{BROWSERLESS_URL}/pressure?token={BROWSERLESS_TOKEN}")
            checks["browserless"] = "ok" if r.status_code == 200 else f"bad ({r.status_code})"
        except Exception as e:  # noqa: BLE001
            checks["browserless"] = f"down: {type(e).__name__}"
    try:
        await _redis.ping()
        checks["redis"] = "ok"
    except Exception as e:  # noqa: BLE001
        checks["redis"] = f"down: {type(e).__name__}"
    return checks


@app.get("/cache/stats")
async def cache_stats() -> dict:
    """Visibility into the broker's redis cache state."""
    keys: list[str] = []
    async for k in _redis.scan_iter("ingest:*"):
        keys.append(k)
    hostlocks: list[str] = []
    async for k in _redis.scan_iter("hostlock:*"):
        hostlocks.append(k)
    return {
        "ingest_keys": len(keys),
        "hostlock_keys": len(hostlocks),
        "cache_ttl_seconds": CACHE_TTL,
        "rate_limit_per_host_seconds": RATE_LIMIT_SECONDS,
    }


@app.delete("/cache")
async def clear_cache() -> dict:
    keys: list[str] = []
    async for k in _redis.scan_iter("ingest:*"):
        keys.append(k)
    if keys:
        await _redis.delete(*keys)
    return {"flushed": len(keys)}
