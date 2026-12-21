# SecureFlow - Monitoring & Observability Guide
# ==============================================
# This document explains the Prometheus and Grafana monitoring stack
# implemented in SecureFlow, including targets, exporters, alerting,
# push gateway, TSDB, and visualization.

## 1. Prometheus Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Prometheus Server                            │
│  ┌─────────────┐  ┌─────────────┐  ┌───────────────────────┐   │
│  │   Scraper   │  │   TSDB      │  │     HTTP Server       │   │
│  │ (scrape cfg)│  │ (storage)   │  │ (port 9090, PromQL)   │   │
│  └─────────────┘  └─────────────┘  └───────────────────────┘   │
│                                                                   │
│  ┌─────────────┐  ┌─────────────┐  ┌───────────────────────┐   │
│  │ Rule Engine │  │  WebUI      │  │     API Client        │   │
│  │ (alert rules│  │ (port 9090) │  │ (programmatic access) │   │
│  │   evaluation│  │             │  │                       │   │
│  └─────────────┘  └─────────────┘  └───────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ▲
                              │ scrape
                              │
          ┌───────────────────┼───────────────────┐
          │                   │                   │
          ▼                   ▼                   ▼
    ┌──────────┐       ┌──────────┐       ┌──────────┐
    │ Node     │       │ cAdvisor   │       │ Pushgateway│
    │ Exporter │       │ (containers│       │ (ephemeral │
    │ :9100    │       │  metrics)  │       │  jobs)     │
    └──────────┘       └──────────┘       └──────────┘
```

---

## 2. Prometheus Components

| Component | Purpose | Port |
|-----------|---------|------|
| **Prometheus Server** | TSDB, scraping, rule evaluation, HTTP server, WebUI | 9090 |
| **Node Exporter** | System metrics (CPU, memory, disk, network) | 9100 |
| **cAdvisor** | Container metrics (Docker/K8s) | 8080 |
| **Push Gateway** | Ephemeral job metrics (short-lived jobs push here) | 9091 |
| **Alertmanager** | Alert routing, deduplication, notifications | 9093 |
| **Postgres Exporter** | SQL database metrics | 9187 |
| **Grafana** | Visualization dashboard | 3000 |

---

## 3. Prometheus Configuration (prometheus.yml)

Key sections:

### global
- `scrape_interval`: How often to scrape targets (15s)
- `evaluation_interval`: How often to evaluate alert rules (15s)
- `external_labels`: Labels added to all metrics

### alerting
- `alertmanagers`: Where to send alerts
- `alert_relabel_configs`: Modify alert labels before sending

### rule_files
- Alert rule definitions in `rules/alert.rules.yml`

### scrape_configs
Defines what targets to scrape:

| Job | Target | Metrics Collected |
|-----|--------|-------------------|
| `prometheus` | localhost:9090 | Prometheus self-metrics |
| `node-exporter` | node-exporter:9100 | CPU, memory, disk, network |
| `cadvisor` | cadvisor:8080 | Container CPU, memory, network |
| `secureflow-app` | secureflow-app:8000 | Application HTTP metrics |
| `pushgateway` | pushgateway:9091 | Ephemeral job metrics |
| `sql-metrics` | postgres-exporter:9187 | Database size, connections, cache hit ratio |

---

## 4. Node Exporter

Node Exporter exposes hardware and kernel metrics from the host.

### Metrics Exported
- `node_cpu_seconds_total` — CPU time by mode (user, system, idle, etc.)
- `node_memory_MemAvailable_bytes` / `node_memory_MemTotal_bytes` — Memory
- `node_disk_io_now` — Disk I/O operations
- `node_network_receive_bytes_total` / `node_network_transmit_bytes_total` — Network
- `node_load1`, `node_load5`, `node_load15` — Load average
- `node_filesystem_size_bytes` / `node_filesystem_free_bytes` — Disk space

### Run Node Exporter
```bash
docker run -d \
  --name node-exporter \
  -p 9100:9100 \
  -v /proc:/host/proc:ro \
  -v /sys:/host/sys:ro \
  -v /:/rootfs:ro \
  prom/node-exporter \
  --path.procfs=/host/proc \
  --path.sysfs=/host/sys \
  --collector.filesystem.ignored-mount-points="^/(sys|proc|dev|host|etc)($$|/)"
```

---

## 5. Push Gateway

Push Gateway is for **ephemeral/short-lived jobs** that cannot be scraped by Prometheus directly (they don't live long enough or are behind firewalls).

### How It Works
1. Short-lived job runs (e.g., CI build, batch job)
2. Job pushes metrics to Push Gateway via HTTP POST
3. Prometheus scrapes Push Gateway
4. Metrics are available in Prometheus TSDB

### Push Metrics
```bash
# Push a metric
echo "secureflow_build_duration 120.5" | curl --data-binary @- http://pushgateway:9091/metrics/job/secureflow-build/instance/build-001

# Using the provided script
./scripts/monitoring/push_gateway.sh secureflow-build build-001 secureflow_build_duration 120.5
```

### Prometheus Scrapes Push Gateway
```yaml
- job_name: 'pushgateway'
  honor_labels: true
  static_configs:
    - targets:
        - 'pushgateway:9091'
```

---

## 6. TSDB (Time Series Database)

Prometheus uses a custom **Time Series Database** for storage:

| Aspect | Description |
|--------|-------------|
| Storage | Local TSDB on HDD/SSD |
| Data model | Metric name + label set + timestamp + value |
| Retention | Configurable (default: 15 days) |
| Compression | Gorilla compression (efficient for time series) |
| Query | PromQL (Prometheus Query Language) |

### TSDB Storage Layout
```
data/
└── 01GRxxx/  (2-hour blocks)
    ├── chunks/    (compressed time series data)
    ├── wal/       (write-ahead log for durability)
    └── meta.json  (block metadata)
```

### Storage Considerations
- **HDD**: Cheaper, higher capacity, slower random access
- **SSD**: Faster queries, better for high cardinality metrics
- **Retention**: `--storage.tsdb.retention.time=15d` (configurable)
- **Size**: `--storage.tsdb.max-bytes` (limits disk usage)

---

## 7. PromQL (Prometheus Query Language)

PromQL is used to query and aggregate metrics.

### Basic Queries
```promql
# All metrics for a job
up{job="secureflow-app"}

# Rate of increase over 5 minutes
rate(http_requests_total[5m])

# Average CPU usage
avg(rate(node_cpu_seconds_total{mode="idle"}[5m])) * 100

# Memory usage percentage
(1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) * 100

# Count of running containers
count(container_memory_usage_bytes{job="cadvisor"})
```

### Aggregation Operators
| Operator | Description |
|----------|-------------|
| `sum()` | Sum values |
| `avg()` | Average values |
| `max()` | Maximum value |
| `min()` | Minimum value |
| `count()` | Count elements |
| `rate()` | Per-second rate of increase |
| `irate()` | Instantaneous rate of increase |

### PromQL in Grafana
- Enter PromQL in panel query editor
- Use template variables for dynamic dashboards
- Visualize as graph, stat, gauge, table, heatmap

---

## 8. Alertmanager

Alertmanager handles alerts sent by Prometheus:

| Feature | Description |
|---------|-------------|
| **Deduplication** | Groups similar alerts |
| **Inhibition** | Suppresses lower-severity alerts when higher exists |
| **Silencing** | Temporarily mute alerts |
| **Routing** | Send alerts to different receivers by label |
| **Notifications** | Email, Slack, PagerDuty, webhook |

### Alert Flow
```
Prometheus Rule Engine
        │
        ▼
   Alert Fired
        │
        ▼
   Alertmanager
        │
        ├─► Email
        ├─► Slack
        ├─► PagerDuty
        └─► Webhook
```

---

## 9. Grafana Visualization

### Architecture
```
Prometheus TSDB ◄── scrape ──┐
                             │
                    ┌────────▼────────┐
                    │   Grafana       │
                    │  (port 3000)    │
                    │                 │
                    │  Data Source:   │
                    │   Prometheus    │
                    │                 │
                    │  Dashboards:    │
                    │   Panels,       │
                    │   Graphs,       │
                    │   Gauges,       │
                    │   Tables        │
                    └─────────────────┘
```

### Grafana Components

| Component | Purpose |
|-----------|---------|
| **Data Source** | Connection to Prometheus (HTTP) |
| **Dashboard** | Collection of panels |
| **Panel** | Individual visualization (graph, stat, gauge, table) |
| **Query** | PromQL query executed against Prometheus |
| **Template Variable** | Dynamic filter (e.g., instance, environment) |
| **Annotation** | Event markers on graphs |
| **Alert** | Grafana-native alerting (separate from Prometheus) |

### Grafana Datasource (datasource.yml)
- Type: `prometheus`
- URL: `http://prometheus:9090`
- Access: `proxy` (Grafana server proxies requests)
- Is Default: `true`

### Dashboard Features
- **Stat panels**: Current values (e.g., app up/down)
- **Gauge panels**: Values with thresholds (e.g., CPU 80% warning)
- **Graph panels**: Time series trends (e.g., request duration)
- **Template variables**: Filter by environment, instance
- **Refresh interval**: Auto-refresh data (30s default)

### Provisioning Grafana
```bash
# Datasources are auto-provisioned from monitoring/grafana/datasource.yml
# Dashboards are auto-provisioned from monitoring/grafana/dashboard.json
# Place these in /etc/grafana/provisioning/ or mount as volumes
```

---

## 10. Complete Monitoring Stack (docker-compose)

Run the full monitoring stack:

```yaml
# monitoring/docker-compose.monitoring.yml (conceptual)
services:
  prometheus:
    image: prom/prometheus:v2.47.0
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - ./rules:/etc/prometheus/rules
      - prometheus_data:/prometheus

  node-exporter:
    image: prom/node-exporter:latest
    ports:
      - "9100:9100"

  cadvisor:
    image: gcr.io/cadvisor/cadvisor:latest
    ports:
      - "8080:8080"
    volumes:
      - /:/rootfs:ro
      - /var/run:/var/run:rw
      - /sys:/sys:ro
      - /var/lib/docker:/var/lib/docker:ro

  pushgateway:
    image: prom/pushgateway:latest
    ports:
      - "9091:9091"

  alertmanager:
    image: prom/alertmanager:latest
    ports:
      - "9093:9093"
    volumes:
      - ./alertmanager.yml:/etc/alertmanager/alertmanager.yml

  grafana:
    image: grafana/grafana:10.1.0
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - ./datasource.yml:/etc/grafana/provisioning/datasources/datasource.yml
      - ./dashboard.json:/etc/grafana/provisioning/dashboards/dashboard.json

volumes:
  prometheus_data:
```

### Access URLs
| Service | URL | Default Credentials |
|---------|-----|---------------------|
| Prometheus | http://localhost:9090 | None |
| PromQL Query | http://localhost:9090/graph | None |
| Node Exporter | http://localhost:9100/metrics | None |
| Push Gateway | http://localhost:9091 | None |
| Alertmanager | http://localhost:9093 | None |
| Grafana | http://localhost:3000 | admin / admin |

---

## 11. Prometheus Targets Page

In Prometheus WebUI (http://localhost:9090/targets):

```
Job                   Instance           State   Last Scrape
─────────────────────────────────────────────────────────────────
prometheus            localhost:9090     UP      2s ago
node-exporter         node-exporter:9100 UP      1s ago
cadvisor              cadvisor:8080      UP      3s ago
secureflow-app        secureflow-app:8000 UP     1s ago
pushgateway           pushgateway:9091   UP      4s ago
sql-metrics           postgres-exporter:9187 UP     2s ago
```

All targets should show **UP** status. If DOWN, check:
- Service is running
- Port is accessible
- Firewall allows traffic
- Target is in scrape_configs

---

## 12. Alert Rules Summary

| Alert | Condition | Severity | Action |
|-------|-----------|----------|--------|
| SecureFlowAppDown | `up == 0` for 1m | Critical | Restart app, check logs |
| SecureFlowAppHighLatency | Avg duration > 0.5s | Warning | Optimize queries, scale |
| NodeHighCPUUsage | CPU > 80% for 5m | Warning | Scale CPU, investigate |
| NodeHighMemoryUsage | Memory > 85% for 5m | Warning | Scale memory, check leaks |
| NodeHighDiskUsage | Disk > 90% | Critical | Clean disk, expand storage |
> Note: the Prometheus/Grafana stack monitors app/infrastructure metrics only.
> Security gate metrics (pass/fail, blocked findings, exception expiries) are
> emitted by `scripts/security_metrics.py` (`make metrics`), not by Prometheus.

---

## 13. Push Gateway vs Scrape Comparison

| Aspect | Scrape (Node Exporter) | Push (Push Gateway) |
|--------|-----------------------|---------------------|
| Initiator | Prometheus pulls | Job pushes |
| Job lifetime | Long-lived services | Short-lived batch jobs |
| Network | Prometheus reaches target | Target reaches Push Gateway |
| Use case | Servers, containers, DBs | CI builds, cron jobs, scripts |
| Example | `node-exporter`, `cadvisor` | `security_scan`, `backup_job` |

---

## 14. SQL Metrics for System Details

The SQL exporter queries PostgreSQL for:
- Database size (`pg_database_size`)
- Active connections (`pg_stat_activity`)
- Cache hit ratio (`blks_hit` / `blks_read`)
- Replication lag (`pg_stat_replication`)
- Long-running queries
- Dead tuples (vacuum monitoring)

These metrics are scraped by Prometheus and visualized in Grafana.
