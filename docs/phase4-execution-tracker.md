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

- PR [#3](https://github.com/MarshallThe3rd/PID-D-09/pull/3) remains open at
  `5fbf2ae`; the T010 simulator suite reports 29 passing tests. The added
  measurement sampler is temporary and range-only; this is not full simulator
  acceptance or reproducibility of complete logical telemetry records.
- PR [#4](https://github.com/MarshallThe3rd/PID-D-09/pull/4) remains open with
  an unapproved T004 proposal.
- Unapproved T001/T002/T003 proposal documents are committed on
  `workstream/m0-decisions` (`2034663`); PR
  [#6](https://github.com/MarshallThe3rd/PID-D-09/pull/6) is open. T001
  schema/identity is not finalized; DR-15 (Spark–Kafka stack) and DR-16
  (FAO-56 contract) remain **OPEN**.
- `RUBRIK.md` and `TOPIK-3.md` have now been provided. A draft requirement
  matrix is being added by PR #6; independent review and any approval of
  proposed scope changes remain pending. The rubric's referenced W1/W3/W5
  checklist is absent from the supplied project README. T006 has known names
  and capabilities; student identifiers and explicit availability/confirmation
  remain outstanding. Ticket assignments remain unchanged.
- Isolated workstream branches have started. Tested partial components are
  present on M2, M3/M4, and M5 branches; they do not complete their dependent
  tickets or establish integration. M1 master-data work is still in progress.
- Separate partial-scope PRs are open for M0–M6: M0
  [#6](https://github.com/MarshallThe3rd/PID-D-09/pull/6), M1
  [#7](https://github.com/MarshallThe3rd/PID-D-09/pull/7), M2
  [#5](https://github.com/MarshallThe3rd/PID-D-09/pull/5), M3/M4
  [#8](https://github.com/MarshallThe3rd/PID-D-09/pull/8), M5
  [#9](https://github.com/MarshallThe3rd/PID-D-09/pull/9), and M6
  [#10](https://github.com/MarshallThe3rd/PID-D-09/pull/10). Existing PRs #3
  and #4 remain open; no PR has been merged.
- This M6 worktree contains documentation scaffolds, not application
  implementation, services, or dashboard definitions. All integration and
  dashboard checks remain pending.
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
| TICKET-001 | M0 — Decisions | Akbar Bintang Kusuma | — | **IN PROGRESS.** Unapproved schema/identity proposal on M0 branch `2034663`, PR #6; team approval is outstanding. |
| TICKET-002 | M0 — Decisions | Akbar Bintang Kusuma | — | **IN PROGRESS.** Unapproved compatibility/bridge proposal on M0 branch `2034663`, PR #6; DR-15 remains OPEN. |
| TICKET-003 | M0 — Decisions | Purnama Ramadhansyah | — | **IN PROGRESS.** Unapproved FAO-56 methods/vectors/tolerances proposal on M0 branch `2034663`, PR #6; DR-16 remains OPEN. |
| TICKET-004 | M0 — Decisions | Purnama Ramadhansyah | — | **IN PROGRESS.** PR #4 is open with an unapproved event-time policy proposal; dependent behavior must not treat it as approved. |
| TICKET-005 | M0 — Decisions | Akbar Bintang Kusuma | — | **IN PROGRESS.** `RUBRIK.md` and `TOPIK-3.md` reviewed; draft mapping is in PR #6 (`docs/assignment-compliance.md`). Second-member review and approval of any proposed SPEC changes remain pending; W1/W3/W5 checklist source is missing. |
| TICKET-006 | M0 — Team setup | Akbar Bintang Kusuma | Team roster | **BLOCKED.** Names/capability areas are known; collect student identifiers and explicit availability/confirmation. Keep approved assignments unchanged. |
| TICKET-007 | M1 — Foundation | Akbar Bintang Kusuma | 002, 005 | **Pending.** Rubric sources are available but the compliance review is not independently reviewed; stack decision and service startup evidence remain pending. |
| TICKET-008 | M1 — Foundation | Gandung Bisma Alvareza | 001, 002, 007 | **Pending.** No database initialization/storage evidence verified; upstream schema and stack gates remain. |
| TICKET-009 | M1 — Foundation | Gandung Bisma Alvareza | 001, 008 | **IN PROGRESS.** Pure master-data validation/access layer is tested (18 tests; branch `workstream/m1-infrastructure`, reviewed commit `341509c`, PR #7); DB schema/seeds, effective dates for defaults, and upstream T001/T008 integration remain pending. |
| TICKET-010 | M2 — Simulator | Akbar Bintang Kusuma | 001, 009 | **Partial foundation only.** PR #3 open at `5fbf2ae`; 29 simulator tests pass for timeline, local PRNG, and temporary range-only measurement sampling. The sampler has no temporal dynamics, stable interval-keyed flow variation, canonical schema, or complete-record reproducibility. T001/T009 integration and full seven-day generation remain pending. |
| TICKET-011 | M2 — Data quality | Akbar Bintang Kusuma | 001, 009, 010 | **IN PROGRESS.** Field validation plus schema-neutral UTC timestamp normalization are tested (19 tests; branch tip `a804328`, PR #5); deterministic injection, identity/config integration, persistence, and watermarks remain pending. |
| TICKET-012 | M2 — Live ingestion | Akbar Bintang Kusuma | 002, 007, 010, 011 | **Pending.** MQTT/bridge/Kafka integration not verified; stack and upstream components remain gates. |
| TICKET-013 | M3 — Streaming core | Purnama Ramadhansyah | 004, 008, 011, 012 | **Pending.** Event-time processing, quarantine, and persistence not verified; T004 proposal remains unapproved. |
| TICKET-014 | M3 — Streaming outputs | Purnama Ramadhansyah | 004, 008, 013 | **IN PROGRESS.** Pure coverage kernel is tested (11 tests; branch tip `648edeb`, PR #8); Spark windows, alerts, rain state, persistence, and T004 approval remain pending. |
| TICKET-015 | M3 — ET calculations | Purnama Ramadhansyah | 003, 004, 009, 013 | **Pending.** ET implementation/evidence not verified; DR-16 and T004 remain open gates. |
| TICKET-016 | M4 — Water model | Purnama Ramadhansyah | 004, 009, 013, 015; shared event contract | **Pending.** Water-balance/correction evidence not verified; shared event contract and upstream results required. |
| TICKET-017 | M4 — Irrigation logic | Purnama Ramadhansyah | 004, 009, 014, 016 | **Pending.** Recommendation lifecycle/safety evidence not verified; depends on event-time and model/output work. |
| TICKET-018 | M4 — Actuation | Akbar Bintang Kusuma | 010, 014; shared event contract; 017 for integration only | **Pending.** Deterministic operator/valve behavior and measured-delivery evidence not verified; recommendation integration waits for T017. |
| TICKET-019 | M5 — Historical data | Gandung Bisma Alvareza | 008, 009, 010, 011 | **Pending.** Seven-day bulk generation/load and rerun evidence not verified. |
| TICKET-020 | M5 — Warehouse | Gandung Bisma Alvareza | 001, 008, 009 | **Pending.** Star-schema implementation/query evidence not verified; depends on the T001 schema decision. |
| TICKET-021 | M5 — Warehouse ETL | Gandung Bisma Alvareza | 015, 016, 018, 019, 020 | **IN PROGRESS.** Standalone lazy bounded chunk helper is tested (8 tests; branch tip `dba9d2f`, PR #9); Pandas/Airflow integration, checkpoints, transforms, and reconciliation remain pending. |
| TICKET-022 | M5 — Reconciliation | Gandung Bisma Alvareza | 004, 019, 020, 021 | **Pending.** Versioned late-data reconciliation not verified; event-time proposal remains unapproved. |
| TICKET-023 | M6 — Dashboard | Gandung Bisma Alvareza | 007, 014, 015, 016, 018, 020, 021, 022 | **Pending.** No dashboard definitions or source tables are present in this worktree; do not create panels until real sources exist. |
| TICKET-024 | M6 — Integration | Akbar Bintang Kusuma | 007–023, 005 | **IN PROGRESS.** Acceptance matrix and tracker are in PR #10; all live/backfill integrations, criterion-level results, and independent review remain pending. |
| TICKET-025 | M6 — Delivery | Gandung Bisma Alvareza | 006, 024 | **Pending.** Final documentation/evidence depends on verified T024 results, T006 identifiers/availability confirmation, and resolution of T005 discrepancies. |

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
