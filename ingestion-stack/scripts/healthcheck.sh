#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# healthcheck.sh — probe every container's health endpoint + per-feed Miniflux state
#
# Usage:
#   ./scripts/healthcheck.sh             # human-readable summary
#   ./scripts/healthcheck.sh --json      # JSON for piping to jq / monitoring
#   ./scripts/healthcheck.sh --feeds     # additionally list erroring Miniflux feeds
#
# Requires: curl, jq, .env in repo root.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

# Load .env (only the keys we need)
if [[ -f "${REPO_ROOT}/.env" ]]; then
    # shellcheck disable=SC1091
    set -a; . "${REPO_ROOT}/.env"; set +a
fi

JSON=0
FEEDS=0
for arg in "$@"; do
    case "$arg" in
        --json)  JSON=1 ;;
        --feeds) FEEDS=1 ;;
    esac
done

MFLUX_API_KEY="${MFLUX_API_KEY:-}"
MFLUX_USER="${MFLUX_USER:-admin}"
MFLUX_PASSWORD="${MFLUX_PASSWORD:-}"

probe() {
    local name="$1" url="$2"
    local code
    code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 "$url" || echo "000")
    if [[ "$code" =~ ^2..$ ]]; then
        echo "{\"service\":\"${name}\",\"url\":\"${url}\",\"status\":\"ok\",\"http\":${code}}"
    else
        echo "{\"service\":\"${name}\",\"url\":\"${url}\",\"status\":\"DOWN\",\"http\":${code}}"
    fi
}

RESULTS=()
RESULTS+=("$(probe miniflux        http://127.0.0.1:8080/healthcheck)")
RESULTS+=("$(probe cti-feed-api    http://127.0.0.1:8200/healthz)")
RESULTS+=("$(probe universal-ingest http://127.0.0.1:8201/healthz)")
RESULTS+=("$(probe flaresolverr    http://127.0.0.1:8191/)")
RESULTS+=("$(probe rsshub          http://127.0.0.1:1200/healthz)")

# browserless requires token-auth
if [[ -n "${BROWSERLESS_TOKEN:-}" ]]; then
    RESULTS+=("$(probe browserless "http://127.0.0.1:3030/pressure?token=${BROWSERLESS_TOKEN}")")
fi

if [[ "$JSON" -eq 1 ]]; then
    printf '['; printf '%s,' "${RESULTS[@]::${#RESULTS[@]}-1}"; printf '%s]\n' "${RESULTS[-1]}"
else
    echo "=== container health ==="
    for r in "${RESULTS[@]}"; do
        svc=$(echo "$r" | jq -r .service)
        st=$(echo "$r" | jq -r .status)
        http=$(echo "$r" | jq -r .http)
        printf "  %-20s %-5s (http %s)\n" "$svc" "$st" "$http"
    done
fi

if [[ "$FEEDS" -eq 1 && -n "$MFLUX_API_KEY" ]]; then
    echo
    echo "=== miniflux feeds (parsing_error_count >= 1) ==="
    curl -s -H "X-Auth-Token: ${MFLUX_API_KEY}" http://127.0.0.1:8200/feeds/health \
        | jq -r '.[] | select(.parsing_error_count >= 1)
                   | "  [\(.parsing_error_count)x errs] feed-\(.id) \(.title) -> \(.feed_url)"'
fi
