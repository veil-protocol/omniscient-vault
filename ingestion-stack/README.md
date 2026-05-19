# omniscient-vault / ingestion-stack

An opinionated, self-hosted CTI ingestion stack built around Miniflux. Eight containers, ~700 lines of Python glue, one `docker compose up -d`. Designed for analysts who want PIR-aware scoring, WAF-bypass for hostile RSS, headless rendering for JS-heavy SPAs, and dark-web routing for `.onion` sources -- without paying for a SaaS.

## What you get

```
                         +-------------------------+
                         |  FlareSolverr  :8191    |<--- WAF / Cloudflare bypass
                         +-------------------------+
                                     ^
                                     |
   OPML --> +-------------+   poll   |              +-----------------------+
            |  miniflux   |---RSS--->+              |  universal-ingest     |
            |  :8080      |          |              |  :8201                |
            |  Go HTTP    |<--XML----+--------------|  /ingest /rss-bridge  |
            +-------------+          |              |  redis cache + tiers  |
                  |                  |              +-----------------------+
                  | entries          |                ^         ^         ^
                  v                  |                |         |         |
            +-------------+          |          +-----+--+ +----+----+ +--+--+
            | miniflux-db |          +--------> |Tier 1  | |browserless| |Tor |
            | postgres    |                     |httpx UA| |:3030      | |9050|
            +-------------+                     +--------+ +-----------+ +----+
                  ^
                  | /v1/entries
                  v
            +----------------+      +-----------------+
            | cti-feed-api   |----->| JSON snapshots  |
            | :8200          |      | ./data/snapshots|
            | PIR scoring    |      +-----------------+
            +----------------+
                  |
                  +--- /feeds/refresh-blocked --> universal-ingest /rss-bridge
                       (closes the WAF-bypass loop for stuck feeds)

            +-------------+      +--------------------+
            |   rsshub    |<---->| rsshub-redis :6379 |
            |   :1200     |      | (also serves       |
            +-------------+      |  universal-ingest  |
                                 |  cache on db1)     |
                                 +--------------------+
```

| Container          | Port (host) | Role                                                                                                                                                                                            |
| ------------------ | ----------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `miniflux`         | 8080        | Primary RSS aggregator; consumes the OPML. Lacks Cloudflare/JS/Tor capability -- that's why universal-ingest exists.                                                                            |
| `miniflux-db`      | (internal)  | Postgres state for Miniflux.                                                                                                                                                                    |
| `rsshub`           | 1200        | Bridges non-RSS sources (Twitter, Telegram, GitHub Releases, Mastodon, etc.). Optional but useful.                                                                                              |
| `rsshub-redis`     | (internal)  | Shared Redis -- db0 for RSSHub cache, db1 for universal-ingest cache.                                                                                                                           |
| `cti-feed-api`     | 8200        | PIR-aware scoring wrapper. Reads Miniflux entries, returns scored JSON snapshots. Also exposes `/feeds/refresh-blocked` to route stuck feeds through universal-ingest.                          |
| `flaresolverr`     | 8191        | Solves Cloudflare/CAPTCHA challenges. Called by universal-ingest when Tier 1 sees a WAF signature.                                                                                              |
| `browserless`      | 3030        | Headless Chromium for JS-heavy SPAs. 2GB shm, stealth mode, token-auth.                                                                                                                         |
| `tor-proxy`        | 9050/8118   | SOCKS5 + HTTP-CONNECT for `.onion` routing. See "Tor binary upgrade" below.                                                                                                                     |
| `universal-ingest` | 8201        | Single-endpoint broker. POST `/ingest` -> auto-tier escalation. GET `/rss-bridge?url=...` -> FlareSolverr unwrap into raw XML for Miniflux to subscribe to. Redis-backed cache + per-host rate-limit. |

## Quick start

```bash
git clone https://github.com/<you>/omniscient-vault.git
cd omniscient-vault/ingestion-stack

cp .env.example .env
$EDITOR .env          # set MFLUX_USER/PASSWORD, POSTGRES_PASSWORD, BROWSERLESS_TOKEN

docker compose up -d
docker compose ps     # all 8 services should be 'Up'
```

Verify each container is reachable:

```bash
./scripts/healthcheck.sh
```

Expected output: every service listed as `ok`.

## First-run setup

1. **Log into Miniflux** at <http://127.0.0.1:8080> with `MFLUX_USER` / `MFLUX_PASSWORD`.
2. **Generate an API key**: Settings -> API Keys -> Create -- give it a name like `cti-feed-api`.
3. **Paste the API key into `.env`** as `MFLUX_API_KEY=...` and restart the stack:

   ```bash
   docker compose up -d --force-recreate cti-feed-api
   ```

4. **Import your OPML**: drop your OPML file into `./data/` and run:

   ```bash
   ./scripts/import-opml.sh ./data/your-feeds.opml
   ```

5. **(Optional) Mark primary feeds** -- write the Miniflux `feed_id` integers you trust most into `./data/primary-feed-ids.json`. Entries from these feeds skip the secondary-acquisition penalty. See `methodology/SCORING-METHODOLOGY.md`.

6. **Verify health and feeds**:

   ```bash
   ./scripts/healthcheck.sh --feeds
   ```

## WAF-bypass setup

Some feeds (vendor research blogs especially) sit behind Cloudflare and reject Miniflux's Go HTTP UA. The fix is to subscribe to them *through* `universal-ingest /rss-bridge`, which fetches via FlareSolverr and returns clean XML.

For each blocked feed (you'll see them in `/feeds/health` with `parsing_error_count >= 1`), edit the Miniflux feed and replace its URL with:

```
http://universal-ingest:8201/rss-bridge?url=<URL-ENCODED original feed URL>
```

You can do this in bulk via SQL inside `miniflux-db` -- see the bottom of `scripts/reset-feed-errors.sql` for a template UPDATE block. Or, the lazy option: run

```bash
curl -X POST http://127.0.0.1:8200/feeds/refresh-blocked
```

which iterates every feed with `parsing_error_count > 0`, fetches it through `universal-ingest`, parses the XML, and writes a recovered snapshot to `./data/recovered/feed-<id>.json`. Schedule this on a cron alongside your daily snapshot cycle.

## Tor / `.onion` setup

The `tor-proxy` container exposes SOCKS5 on `127.0.0.1:9050`. `universal-ingest` is pre-wired:

* Any `.onion` URL POSTed to `/ingest` auto-routes through Tor (`tier_used: "1+tor"`).
* You can also force Tor for a clearnet URL: `POST /ingest {"url": "https://example.com", "tier": "4"}`.

Verify the circuit is healthy and your exit IP differs from clearnet:

```bash
curl -s -x socks5://127.0.0.1:9050 https://api.ipify.org
curl -s                                  https://api.ipify.org
```

The two should differ.

### Tor binary upgrade

The default `dperson/torproxy` image ships an older Tor build. For 2025/2026 onion-service compatibility you may want to rebuild with a current Tor (0.4.8+). Minimal Dockerfile:

```dockerfile
FROM alpine:3.20
RUN apk add --no-cache tor obfs4proxy
COPY torrc /etc/tor/torrc
EXPOSE 9050 8118
USER tor
ENTRYPOINT ["/usr/bin/tor", "-f", "/etc/tor/torrc"]
```

Build, push to your registry, and swap the `image:` line in `docker-compose.yml`.

## Scoring customization

Out of the box `cti-feed-api` scores entries against seven generic Priority Intelligence Requirements (PIR-1 through PIR-7) covering perimeter, identity, ransomware, geopolitical, evasion, infostealers, and regulatory. The `ORG_STACK_KEYWORDS` list is empty by default -- this is intentional. You are expected to populate it with the vendors and internal product names that matter to your environment.

See **`methodology/SCORING-METHODOLOGY.md`** for the full keyword model, formula derivation, and tuning loop.

Pick a sector preset in `.env`:

```bash
SECTOR_PRESET=financial      # or: healthcare | defense | tech | manufacturing
```

Then edit `cti-feed-api/app.py` directly to add keywords, adjust weights, or define a new sector preset. Treat the keyword sets as code -- version-control them.

## Common operational gotchas

* **NVD RSS is retired.** NIST removed `nvd-rss.xml` and `nvd-rss-analyzed.xml`. They return 404. Use the JSON API instead (`https://services.nvd.nist.gov/rest/json/cves/2.0?resultsPerPage=20`) and bridge it to RSS via RSSHub's `/nvd` route or a custom adapter. Don't waste time debugging the 404s.
* **Cloudflare-blocked Tier-1 sources.** Common offenders observed in the wild include vendor research blogs hosted on Cloudflare (Check Point Research, Krebs on Security, DataBreaches.net, Help Net Security, RAND blog, Semperis, Armis, Otorio, KELA). The fix is the `/rss-bridge` pattern above.
* **Miniflux silently disables feeds after N parse errors.** Default `POLLING_PARSING_ERROR_LIMIT=5` (we lowered from upstream default 10). Once a feed is disabled you must reset it -- see `scripts/reset-feed-errors.sql`. Without this, feeds quietly stop and you discover the gap a week later.
* **Browserless is idle by default.** Nothing in the auto-tier path picks Tier 3 unless the response markup signals it (React/Vue empty root + < 5KB body) or you force it (`render_js: true`). If you have a known-JS-heavy source list, hit it explicitly with `tier: "3"`.
* **Duplicate feeds creep in over re-imports.** OPML re-imports can create HTTP/HTTPS duplicate rows in `feeds`. Run a periodic audit -- `SELECT lower(feed_url), count(*) FROM feeds GROUP BY 1 HAVING count(*) > 1;`
* **The cache TTL must be < the Miniflux poll interval.** Default `INGEST_CACHE_TTL=600` (10m), `MFLUX_POLLING_FREQUENCY=15` (15m). If you raise the cache TTL above the poll interval, Miniflux pulls stale XML from `/rss-bridge` on every poll.

## Health-check commands

```bash
# All-container summary
./scripts/healthcheck.sh

# JSON for monitoring
./scripts/healthcheck.sh --json

# Include erroring Miniflux feeds
./scripts/healthcheck.sh --feeds

# universal-ingest cache state
curl -s http://127.0.0.1:8201/cache/stats | jq .

# PIR coverage (rolling 7d)
curl -s http://127.0.0.1:8200/pirs/coverage | jq .

# Recover stuck feeds via universal-ingest
curl -sX POST http://127.0.0.1:8200/feeds/refresh-blocked | jq .
```

## Daily snapshot cycle

Schedule via `cron` or your orchestrator of choice:

```cron
# AM cycle
0 8 * * * /opt/omniscient-vault/ingestion-stack/scripts/healthcheck.sh --feeds >> /var/log/cti.log
5 8 * * * curl -sX POST http://127.0.0.1:8200/feeds/refresh-blocked  >> /var/log/cti.log
10 8 * * * curl -s http://127.0.0.1:8200/cycle/snapshot/am           >> /var/log/cti.log
```

This produces one JSON snapshot per cycle at `./data/snapshots/feed-data-<YYYY-MM-DD>-am.json`.

## Backup and restore

The only stateful container is `miniflux-db`. Daily dump:

```bash
docker compose exec -T miniflux-db \
    pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --no-owner \
    | gzip > backups/miniflux-$(date +%Y-%m-%d).sql.gz
```

Restore into a fresh stack:

```bash
docker compose up -d miniflux-db
gunzip -c backups/miniflux-2026-05-01.sql.gz \
    | docker compose exec -T miniflux-db psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"
docker compose up -d miniflux
```

Snapshots under `./data/snapshots/` are flat JSON -- back them up with whatever you back up the rest of the host with. The recovered-feeds dir (`./data/recovered/`) is regenerated automatically each refresh cycle and does not need backup.

## Security defaults

* Every port is bound to `127.0.0.1` -- expose via a reverse proxy with TLS if you need remote access.
* Browserless requires `BROWSERLESS_TOKEN`. Without it, `/content` and `/pressure` reject requests.
* The Miniflux admin password and Postgres password are set from `.env` at first start; rotate them in the Miniflux UI (Settings -> Security) and in the Postgres DB respectively, then update `.env` to match.
* Don't commit `.env`. The provided `.gitignore` covers it.
* The `data/primary-feed-ids.json` file and `data/snapshots/` are operator-local -- decide whether you want them in the repo or excluded.

## Project layout

```
ingestion-stack/
+-- .env.example
+-- .gitignore
+-- docker-compose.yml
+-- README.md
+-- cti-feed-api/
|   +-- Dockerfile
|   +-- app.py
|   +-- requirements.txt
+-- universal-ingest/
|   +-- Dockerfile
|   +-- app.py
|   +-- requirements.txt
+-- methodology/
|   +-- SCORING-METHODOLOGY.md
+-- scripts/
    +-- healthcheck.sh
    +-- import-opml.sh
    +-- reset-feed-errors.sql
```

## License

MIT. See `LICENSE` at the repo root.
