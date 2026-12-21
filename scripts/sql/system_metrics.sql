-- ============================================================================
# SecureFlow - SQL System Metrics Queries
# ============================================================================
# These queries are used by the SQL exporter (postgres_exporter) to collect
# system-level metrics from the PostgreSQL database and expose them to
# Prometheus for visualization in Grafana.
#
# The Node Exporter scrapes OS-level metrics, while these SQL queries
# scrape database-level metrics.
# ============================================================================

-- 1. Database Size Query
-- Returns the size of each database in bytes
SELECT
  datname AS database_name,
  pg_database_size(datname) AS size_bytes
FROM pg_database
WHERE datistemplate = false;

-- 2. Connection Count Query
-- Returns the number of active connections per database
SELECT
  datname AS database_name,
  count(*) AS active_connections
FROM pg_stat_activity
GROUP BY datname;

-- 3. Database Statistics Query
-- Returns tuples fetched, inserted, updated, deleted
SELECT
  datname AS database_name,
  tup_returned AS tuples_returned,
  tup_fetched AS tuples_fetched,
  tup_inserted AS tuples_inserted,
  tup_updated AS tuples_updated,
  tup_deleted AS tuples_deleted
FROM pg_stat_database
WHERE datistemplate = false;

-- 4. Cache Hit Ratio Query
-- Returns the buffer cache hit ratio (should be > 0.99 for healthy DB)
SELECT
  datname AS database_name,
  round(
    (sum(blks_hit)::float / NULLIF(sum(blks_hit) + sum(blks_read), 0)) * 100,
    2
  ) AS cache_hit_ratio_percent
FROM pg_stat_database
WHERE datistemplate = false
GROUP BY datname;

-- 5. Replication Lag Query (for primary-replica setups)
-- Returns replication lag in bytes
SELECT
  application_name AS replica_name,
  state AS replication_state,
  sent_lsn AS sent_lsn,
  write_lsn AS write_lsn,
  flush_lsn AS flush_lsn,
  replay_lsn AS replay_lsn,
  pg_wal_lsn_diff(sent_lsn, replay_lsn) AS replication_lag_bytes
FROM pg_stat_replication;

-- 6. Long-Running Queries Query
-- Returns queries running longer than 5 minutes
SELECT
  pid AS process_id,
  now() - query_start AS duration,
  state AS query_state,
  query AS query_text
FROM pg_stat_activity
WHERE state != 'idle'
  AND now() - query_start > interval '5 minutes';

-- 7. Dead Tuples Query (for vacuum monitoring)
-- Returns dead tuples count per table (indicates need for vacuum)
SELECT
  relname AS table_name,
  n_dead_tup AS dead_tuples,
  n_live_tup AS live_tuples,
  round(
    (n_dead_tup::float / NULLIF(n_live_tup, 0)) * 100,
    2
  ) AS dead_tuple_ratio_percent
FROM pg_stat_user_tables
WHERE n_dead_tup > 0;

-- ============================================================================
# Prometheus SQL Exporter Configuration (prometheus.yml addition):
#
# - job_name: 'postgres-exporter'
#   static_configs:
#     - targets:
#         - 'postgres-exporter:9187'
#   scrape_interval: 30s
# ============================================================================
