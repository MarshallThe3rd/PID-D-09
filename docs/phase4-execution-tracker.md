# Phase 4 execution tracker — 25 tickets

- **Status:** Planning and progress scaffold; not a completion report
- **Baseline date:** 2026-12-05
- **Canonical ticket/dependency source:** [`tickets/README.md`](../tickets/README.md)
- **Acceptance scaffold:** [`acceptance-evidence.md`](acceptance-evidence.md)

Dependencies below reproduce the official ticket index. Status records only the
verified baseline supplied for this tracker; an isolated branch starting is not
evidence that its implementation, tests, service, integration, or acceptance is
complete. Integration acceptance remains **PENDING** across the workstream.

## Current baseline and gates

- PR #3 is open at `d953bc0`. Its T010 foundation tests previously reported 23
  passing; this is not a full simulator acceptance result. T010 still needs the
  T001/T009-dependent telemetry generator work.
- PR #4 is open with a T004 proposal; the proposal is unapproved.
- T001 schema/identity decision work is not implemented. DR-15 (Spark–Kafka stack)
  and DR-16 (FAO-56 contract) remain **OPEN**.
- T005 is blocked on the official lecturer assignment/rubric. T006 is blocked on
  student identifiers and explicit availability/confirmation. The provided
  capability areas are recorded below; ticket assignments remain unchanged.
- Other workstreams are starting on isolated branches, but no downstream completion
  is claimed. This M6 worktree contains no implementation, tests, service
  configuration, or dashboard definitions; all integration and dashboard checks
  remain pending.
- Decision status is unchanged: DR-11 and DR-14 are **APPROVED**; DR-15 and DR-16
  are **OPEN**. Other decision statuses are not inferred or changed here.

## Team information supplied for TICKET-006

| Member | Provided capability areas | Still needed for TICKET-006 |
|---|---|---|
| Akbar Bintang Kusuma | Backend, MQTT/Kafka, architecture | Student identifier and explicit availability/confirmation |
| Purnama Ramadhansyah | Spark, irrigation, water balance, FAO-56, alerts | Student identifier and explicit availability/confirmation |
| Gandung Bisma Alvareza | Database/persistence, ETL/Airflow, warehouse, Grafana | Student identifier and explicit availability/confirmation |

These are informational only; the ticket owners and assignments below are
unchanged.

## Ticket tracker

| Ticket | Milestone | Primary owner | Official dependencies | Current status / next gate |
|---|---|---|---|---|
| TICKET-001 | M0 — Decisions | Akbar Bintang Kusuma | — | **Not implemented.** Finalize schema and identity; required before dependent simulator/data work. |
| TICKET-002 | M0 — Decisions | Akbar Bintang Kusuma | — | **Pending decision.** DR-15 is OPEN; select and approve compatible stack/bridge before treating downstream integration as ready. |
| TICKET-003 | M0 — Decisions | Purnama Ramadhansyah | — | **Pending decision.** DR-16 is OPEN; verify FAO-56 formulas, inputs, vectors, and tolerances. |
| TICKET-004 | M0 — Decisions | Purnama Ramadhansyah | — | **PR #4 open; proposal unapproved.** Obtain approval for event-time ordering/finalization contract before dependent behavior is accepted. |
| TICKET-005 | M0 — Decisions | Akbar Bintang Kusuma | — | **Blocked.** Obtain and verify the official lecturer assignment/rubric; do not infer requirements. |
| TICKET-006 | M0 — Team setup | Akbar Bintang Kusuma | Team roster | **Blocked in part.** Names/capability areas are supplied; collect student identifiers and explicit availability/confirmation. Do not change assignments. |
| TICKET-007 | M1 — Foundation | Akbar Bintang Kusuma | 002, 005 | **Pending.** Branch work may start; stack and rubric gates remain unresolved; no service startup evidence. |
| TICKET-008 | M1 — Foundation | Gandung Bisma Alvareza | 001, 002, 007 | **Pending.** No database initialization/storage evidence verified; upstream schema and stack gates remain. |
| TICKET-009 | M1 — Foundation | Gandung Bisma Alvareza | 001, 008 | **Pending.** Effective-dated master configuration not verified; depends on T001 schema decision. |
| TICKET-010 | M2 — Simulator | Akbar Bintang Kusuma | 001, 009 | **Partial foundation only.** PR #3 open at `d953bc0`; 23 foundation tests previously passed. Generator work still requires T001/T009; no integrated telemetry acceptance. |
| TICKET-011 | M2 — Data quality | Akbar Bintang Kusuma | 001, 009, 010 | **Pending.** DQ injection/validation outcomes and tests not verified; depends on schema/configuration and simulator work. |
| TICKET-012 | M2 — Live ingestion | Akbar Bintang Kusuma | 002, 007, 010, 011 | **Pending.** MQTT/bridge/Kafka integration not verified; stack and upstream components remain gates. |
| TICKET-013 | M3 — Streaming core | Purnama Ramadhansyah | 004, 008, 011, 012 | **Pending.** Event-time processing, quarantine, and persistence not verified; T004 proposal remains unapproved. |
| TICKET-014 | M3 — Streaming outputs | Purnama Ramadhansyah | 004, 008, 013 | **Pending.** KPI, alert, and rain-state outputs/tests not verified. |
| TICKET-015 | M3 — ET calculations | Purnama Ramadhansyah | 003, 004, 009, 013 | **Pending.** ET implementation/evidence not verified; DR-16 and T004 remain open gates. |
| TICKET-016 | M4 — Water model | Purnama Ramadhansyah | 004, 009, 013, 015; shared event contract | **Pending.** Water-balance/correction evidence not verified; shared event contract and upstream results required. |
| TICKET-017 | M4 — Irrigation logic | Purnama Ramadhansyah | 004, 009, 014, 016 | **Pending.** Recommendation lifecycle/safety evidence not verified; depends on event-time and model/output work. |
| TICKET-018 | M4 — Actuation | Akbar Bintang Kusuma | 010, 014; shared event contract; 017 for integration only | **Pending.** Deterministic operator/valve behavior and measured-delivery evidence not verified; recommendation integration waits for T017. |
| TICKET-019 | M5 — Historical data | Gandung Bisma Alvareza | 008, 009, 010, 011 | **Pending.** Seven-day bulk generation/load and rerun evidence not verified. |
| TICKET-020 | M5 — Warehouse | Gandung Bisma Alvareza | 001, 008, 009 | **Pending.** Star-schema implementation/query evidence not verified; depends on the T001 schema decision. |
| TICKET-021 | M5 — Warehouse ETL | Gandung Bisma Alvareza | 015, 016, 018, 019, 020 | **Pending.** Chunked Airflow/Pandas processing and reconciliation evidence not verified. |
| TICKET-022 | M5 — Reconciliation | Gandung Bisma Alvareza | 004, 019, 020, 021 | **Pending.** Versioned late-data reconciliation not verified; event-time proposal remains unapproved. |
| TICKET-023 | M6 — Dashboard | Gandung Bisma Alvareza | 007, 014, 015, 016, 018, 020, 021, 022 | **Pending.** No dashboard definitions or source tables are present in this worktree; do not create panels until real sources exist. |
| TICKET-024 | M6 — Integration | Akbar Bintang Kusuma | 007–023, 005 | **Scaffold only.** This matrix is an early target map; live/backfill integrations, acceptance results, and independent review remain pending. |
| TICKET-025 | M6 — Delivery | Gandung Bisma Alvareza | 006, 024 | **Pending.** Final documentation/evidence depends on verified T024 results, T006 identifiers/availability confirmation, and T005 rubric findings. |

## Progress recording rules

1. Keep ticket dependencies exactly aligned with the canonical ticket index; record
   any approved change there first.
2. Update a status only when its required deliverable and evidence are reviewable.
   Branch creation, planned targets, or passing foundation tests are not ticket
   completion.
3. Keep all service integration, dashboard, backfill, and end-to-end acceptance
   claims pending until reproducible evidence is linked.
4. Preserve open decisions and blocked inputs; do not invent schema, rubric,
   student identifiers, availability/confirmation, or source-table details.
