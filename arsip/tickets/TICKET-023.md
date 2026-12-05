# TICKET-023 — Provision Grafana dashboards

- **Status:** Proposed
- **Milestone:** M6 — Dashboard
- **Primary Owner:** Gandung Bisma Alvareza
- **Related requirements:** SPEC §§3.3, 15.4, 17.4
- **Blocked by:** TICKET-007, TICKET-014, TICKET-015, TICKET-016, TICKET-018, TICKET-020, TICKET-021, TICKET-022

## Objective

Provision repeatable dashboards for live zone operations, data quality, and seven-day historical analysis using the approved real-time and warehouse outputs.

## Scope and boundaries

- Provide a live view for six zones showing soil values/confidence, deficit, rain/weather state, ET, recommendations, valve status/delivery, and active alerts.
- Provide data-quality/freshness panels for device coverage, duplicates, invalid/quarantined/late records, and pipeline health.
- Provide historical views for hourly/daily water balance, rain, ETc, irrigation volume, alerts, and revisions.
- Do not create metrics unsupported by source tables.

## Expected files

- `grafana/provisioning/` data sources and dashboard definitions
- `docs/dashboards.md` panel meaning and operator guide
- `tests/grafana/` provisioning/query smoke checks

## Acceptance criteria

- Dashboards load automatically from a fresh Compose environment.
- Panel values and units match source tables and distinguish missing/low-confidence data.
- Historical revisions are visible without hiding superseded results.
- Current panels read delivery, balance/soil state, and trigger state from the same committed reconciliation bundle and never mix current and superseded versions.
- Dashboard queries remain bounded and usable for the seven-day dataset.
- No secrets are embedded in provisioning files.

## Testing / validation

- Start Grafana through Compose and verify provisioned data sources and dashboards.
- Load representative live and warehouse rows and compare displayed values with SQL results.
- Test no-data and insufficient-coverage states for misleading zero/green outputs.
- Load two reconciliation bundle versions and verify current panels display only the atomically selected bundle while historical views retain superseded versions.

## Definition of Done

- Dashboards and panel guide are reviewed against SPEC.
- Provisioning is reproducible and smoke-tested.
- All metrics have clear names, units, and source lineage.
