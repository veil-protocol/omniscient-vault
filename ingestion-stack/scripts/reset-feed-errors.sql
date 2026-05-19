-- SPDX-License-Identifier: MIT
-- reset-feed-errors.sql — reset stuck Miniflux feeds whose parsing_error_count
-- has hit POLLING_PARSING_ERROR_LIMIT (auto-disable threshold).
--
-- Usage (run inside miniflux-db container):
--   docker compose exec miniflux-db \
--       psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
--            -f /reset-feed-errors.sql
--
-- ...or mount this file and pipe via psql -f. Edit the WHERE clause to scope:
--   * by id list   : WHERE id IN (1, 2, 3)
--   * by category  : WHERE category_id = X
--   * by error msg : WHERE parsing_error_msg ILIKE '%cloudflare%'
--   * all stuck    : WHERE parsing_error_count > 0   -- (default below)
--
-- After UPDATE, Miniflux will re-attempt the feed within POLLING_FREQUENCY mins.

BEGIN;

-- Inspect before:
SELECT id, title, parsing_error_count, parsing_error_msg, disabled
FROM   feeds
WHERE  parsing_error_count > 0 OR disabled = TRUE
ORDER  BY parsing_error_count DESC, id ASC;

-- Reset error counters + re-enable + force immediate next check.
UPDATE feeds
SET    parsing_error_count = 0,
       parsing_error_msg   = '',
       disabled            = FALSE,
       next_check_at       = NOW()
WHERE  parsing_error_count > 0
   OR  disabled = TRUE;

-- Inspect after:
SELECT count(*) AS feeds_reset
FROM   feeds
WHERE  parsing_error_count = 0
  AND  disabled = FALSE
  AND  next_check_at <= NOW();

COMMIT;

-- ---------------------------------------------------------------------------
-- Bonus snippet: delete orphan duplicate feed rows (HTTP/HTTPS variants of
-- the same canonical URL). Audit identified this as a real failure class.
-- Uncomment + edit the id list as needed.
--
-- BEGIN;
--   SELECT id, title, feed_url FROM feeds WHERE id IN (57, 67, 87, 95);
--   DELETE FROM entries WHERE feed_id IN (57, 67, 87, 95);
--   DELETE FROM feeds   WHERE id      IN (57, 67, 87, 95);
-- COMMIT;
