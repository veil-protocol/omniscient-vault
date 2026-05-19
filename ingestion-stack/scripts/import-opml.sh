#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# import-opml.sh — push an OPML file to Miniflux via the cti-feed-api wrapper.
#
# Usage:
#   ./scripts/import-opml.sh path/to/feeds.opml
#   ./scripts/import-opml.sh                     # default: ./data/omniscient-cti-feeds.opml
#
# Prereqs:
#   1. Stack is running (docker compose up -d)
#   2. .env contains MFLUX_API_KEY (created after first Miniflux login at /settings)
#   3. OPML file is inside the bind-mounted host data dir (DATA_DIR in .env)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

if [[ -f "${REPO_ROOT}/.env" ]]; then
    # shellcheck disable=SC1091
    set -a; . "${REPO_ROOT}/.env"; set +a
fi

DATA_DIR="${DATA_DIR:-./data}"
HOST_OPML="${1:-${DATA_DIR}/omniscient-cti-feeds.opml}"

if [[ ! -f "$HOST_OPML" ]]; then
    echo "ERROR: OPML file not found on host: $HOST_OPML" >&2
    exit 1
fi

# Translate host path -> container path (cti-feed-api mounts DATA_DIR at /data)
HOST_DATA_ABS="$(cd "$(dirname "$DATA_DIR")" && pwd)/$(basename "$DATA_DIR")"
HOST_OPML_ABS="$(cd "$(dirname "$HOST_OPML")" && pwd)/$(basename "$HOST_OPML")"
CONTAINER_OPML="/data/${HOST_OPML_ABS#${HOST_DATA_ABS}/}"

echo "Host file       : $HOST_OPML_ABS"
echo "Container path  : $CONTAINER_OPML"
echo "Importing via cti-feed-api ..."

curl -sS -X POST \
    -H "X-Auth-Token: ${MFLUX_API_KEY:-}" \
    "http://127.0.0.1:8200/import-opml?opml_path=${CONTAINER_OPML}" \
    | jq .

echo "Done. Run ./scripts/healthcheck.sh --feeds to verify subscriptions."
