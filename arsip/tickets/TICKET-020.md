# TICKET-020 — Create warehouse dimensions and facts

- **Status:** Proposed
- **Milestone:** M5 — Warehouse
- **Primary Owner:** Gandung Bisma Alvareza
- **Related requirements:** SPEC §§3.3, 15.1–15.2
- **Blocked by:** TICKET-001, TICKET-008, TICKET-009

## Objective

Define the `irrigation_warehouse` star schema for traceable zone-hourly, alert, and irrigation-event analysis.

## Scope and boundaries

- Define dimensions and keys for time, zone, device, and effective-dated configuration as needed by SPEC.
- Define facts for hourly zone measurements/water-balance values, alerts, and recommendation/operator/actuation events.
- Preserve event time, source identity, data-quality/coverage confidence, and calculation/configuration versions.
- Do not implement Airflow/Pandas loading.

## Expected files

- `sql/warehouse/` versioned DDL and indexes
- `docs/warehouse-schema.md` grain, keys, lineage, and retention
- `tests/warehouse/` schema and constraint checks

## Acceptance criteria

- Each fact has a declared grain and stable key that prevents duplicate loads.
- Provisional/final and corrected/superseded results remain distinguishable.
- Missing/insufficient-coverage values are represented as missing with quality metadata, never zero-filled.
- Schema supports the required historical Grafana views and project reporting.
- DDL can initialize a fresh warehouse without changing the other MySQL databases.

## Testing / validation

- Apply DDL twice according to its documented migration behavior.
- Insert representative rows for each fact and verify key, lineage, version, and nullability constraints.
- Review every stored measure's unit and source against SPEC.

## Definition of Done

- Schema and grain documentation are reviewed and tested.
- All tables are in the separate warehouse database.
- ETL logic remains in TICKET-021/022.
