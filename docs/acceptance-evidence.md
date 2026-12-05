# TICKET-024 — Early SPEC-to-test acceptance matrix

- **Status:** Scaffold only — not acceptance evidence or a completion claim
- **Baseline date:** 2026-12-05
- **Requirements baseline:** [`SPEC.md`](../SPEC.md), especially §17
- **Related work:** [`TICKET-024`](../tickets/TICKET-024.md) · [Phase 4 execution tracker](phase4-execution-tracker.md)

This matrix maps every criterion in SPEC §17, including its assignment checklist and
final-report requirements, to a future test or evidence target. Targets are plans,
not files or tests known to exist. Every criterion remains **PENDING** until its
evidence is produced and reviewed. Integration, service, dashboard, and end-to-end
evidence are all pending.

The current M6 worktree contains the SPEC and ticket documents, but no application
implementation, test suite, service configuration, or dashboard definitions. No
tests or services were run for this scaffold. Open partial-scope PRs include T010
timeline foundations and a temporary range-only measurement sampler (#3), the
unapproved T004 proposal (#4), M2 field validation
and timestamp normalization (#5), M0 proposals/status corrections (#6), M1
master-data validation (#7), the M3/M4 coverage kernel (#8), the M5 chunk helper
(#9), and this M6 documentation scaffold (#10). Their isolated tests and documents
do not satisfy integrated acceptance criteria or establish implementation in this
worktree.

**Status key:** `PENDING` = no criterion-level passing test or reproducible evidence
is attached here. A suggested target does not assert that the target exists.

## External assignment inputs

The project owner provided `RUBRIK.md` and `TOPIK-3.md` for review. A separate
draft requirement mapping is being added by PR #6 as
[`docs/assignment-compliance.md`](../assignment-compliance.md). That matrix is
not yet independently reviewed, and identified gaps are not approved SPEC
changes. The rubric points to W1/W3/W5 item lists in a README, but the supplied
project README does not contain those lists; obtain the referenced milestone
checklist before claiming that part of rubric coverage.

TICKET-006 has the supplied three-member roster and capability areas; student
identifiers and explicit availability/confirmation are still pending.
Existing ticket owners are unchanged.

## 17.1 Assignment-scale and reproducibility

| SPEC criterion | Required source sections | Test/evidence target (to be created or run) | Status |
|---|---|---|---|
| Exactly 20 devices: 12 soil sensors, 2 weather stations, 6 valves | §§4.1, 17.1 | Configuration assertion plus generated device-count report | PENDING |
| Default cadence/interval produces 12,096,000 logical messages in the exact seven-day range before retransmissions | §§5.2, 6.1, 17.1 | Simulator count test and backfill count report using the configured half-open period | PENDING |
| Same seed/configuration reproduces logical records, IDs, DQ selections, and event-time results | §§5.1, 6.2, 7.1, 17.1 | Repeat-run comparison of canonical records, IDs, injection selections, and outputs | PENDING |
| Repeated Mongo imports, Spark processing, Airflow chunks, and backfills are idempotent | §§3.1–3.3, 14.1, 17.1 | Component rerun tests and before/after logical-record and fact counts | PENDING |

## 17.2 Pipeline and data quality

| SPEC criterion | Required source sections | Test/evidence target (to be created or run) | Status |
|---|---|---|---|
| Live path traverses MQTT QoS 1, bridge, Kafka, Spark, Mongo raw storage, and MySQL real-time output | §§3.1, 5, 17.2 | Repeatable live end-to-end test with message-ID trace across each hop | PENDING |
| Seven-day bulk backfill and metadata reach Mongo without bypassing DQ accounting | §§3.2–3.3, 6.1, 7, 17.2 | Backfill integration run; reconcile input, stored, and DQ-accounting totals | PENDING |
| Five DQ categories are independently configurable, deterministic, and measured at required defaults/denominators | §§7.1–7.2, 17.2 | Per-category injection/handling tests and configured-versus-actual rate report | PENDING |
| 300 mm/hour rainfall limit yields approximately 0.0833 mm per one-second interval; live/backfill boundary treatment agrees | §§5.2, 7.3, 17.2 | Boundary-value tests through both live and bulk validation paths | PENDING |
| Duplicate rainfall and flow do not inflate aggregates or delivered volume | §§5.1, 5.3, 7.2, 9.1, 12.3, 17.2 | Duplicate replay tests comparing aggregate and water-volume results | PENDING |
| Missing/invalid fields are not zero-filled; other valid fields in a partial message remain processable | §§7.2–7.3, 17.2 | Partial-message tests verifying field-level exclusion and unaffected valid fields | PENDING |
| Within-watermark late events update eligible outputs; beyond-watermark events are quarantined and auditable | §§7.5, 8–9, 17.2 | Event-time tests on both sides of the watermark plus quarantine/audit assertions | PENDING |
| Supported alternate formats normalize; ambiguous/unsupported formats are quarantined | §§5.1, 7.2, 7.4, 17.2 | Parameterized normalization and rejection tests preserving original representations | PENDING |
| Bounds, field quarantine, alert/DQ separation, and source-payload immutability are verified | §§3.3, 7.2–7.4, 9.2, 17.2 | Validation tests plus raw-payload comparison and separate DQ/operational-alert assertions | PENDING |

## 17.3 Streaming, freshness, and alerts

| SPEC criterion | Required source sections | Test/evidence target (to be created or run) | Status |
|---|---|---|---|
| 5- and 30-minute tumbling windows use event time and 120-second allowed lateness | §§7.5, 9.1, 17.3 | Window-boundary and late-arrival integration tests | PENDING |
| 90% device/measurement coverage thresholds and both/one/neither soil-sensor confidence rules are applied without treating gaps as zero | §§9.1, 17.3 | Threshold tests at 269/270 and 1,619/1,620 intervals, plus zone sensor-combination cases | PENDING |
| Soil/weather freshness uses event-time clock with five-second defaults | §§8, 17.3 | Simulation-clock freshness tests at and around the five-second boundary | PENDING |
| Soil alerts use strict boundaries, edge-triggering, automatic resolution, and idempotent transitions | §§9.2, 17.3 | Boundary and state-transition tests including duplicate, invalid, stale, and normal readings | PENDING |
| Rain holdoff, uncertain-weather suppression, and affected-zone mapping work | §§4.1, 8, 9.3, 17.3 | Rain/weather state tests asserting station-to-zone propagation and valve safety effects | PENDING |

## 17.4 ET, water balance, and recommendations

| SPEC criterion | Required source sections | Test/evidence target (to be created or run) | Status |
|---|---|---|---|
| Hourly provisional and independent daily final ET₀ use the approved FAO-56 method and coverage rules | §§10.1–10.4, 18, 17.4 | Approved reference vectors/tolerances plus hourly/daily coverage and status tests | PENDING |
| Kc/root-depth stage transitions use simulated crop age and configured version | §§4.2–4.3, 10.4, 13, 17.4 | Crop-day boundary tests using effective-dated configuration | PENDING |
| Water balance covers deficit, surplus, infiltration/runoff, drainage, irrigation conversion, wilting cap, unmet ET, and correction | §§11.1–11.4, 12.3, 17.4 | Focused state-transition tests for each term and capacity boundary | PENDING |
| Soil correction runs once per five-minute boundary, handles two/one/no fresh sensors, and is idempotent | §§9.1, 11.3, 17.4 | Boundary, sensor-availability, confidence, and repeated-correction tests | PENDING |
| Recommendations trigger at ≥20 mm on upward crossing, respect storage/rain/freshness, and do not repeat until re-armed | §§8–9, 11.3, 12.1, 17.4 | Trigger-state tests for crossing, active recommendation, re-arm, and safety blocks | PENDING |
| Blocked crossings defer and re-evaluate; completed crops and below-threshold deficits discard the deferred trigger | §§4.3, 9.3, 12.1, 17.4 | Rain/weather holdoff and deferred-trigger lifecycle tests | PENDING |
| Proposed dose is capped by modeled available storage; zero capacity records `NO_AVAILABLE_STORAGE_CAPACITY` and cannot create an actionable recommendation | §§11.2, 12.1, 17.4 | Dose-cap and zero-capacity tests with persisted audit fields | PENDING |
| Crop recommendations stop from Day 120 while telemetry/monitoring continue; replanting requires explicit configuration | §§4.2–4.3, 12.1, 17.4 | Day 119/120 boundary test for recommendations and continued telemetry/alerts | PENDING |
| Operator uses deterministic 70/30 decision after 60 simulated seconds; pending cancellation and actuation stop/timeout cases are tested | §§6.2, 12.2–12.3, 17.4 | Seeded decision tests and event-time cancellation, rain, weather, flow-timeout, and interruption scenarios | PENDING |
| Proposed volume remains distinct from measured delivery and final-interval overshoot is preserved | §§5.3, 12.1–12.3, 17.4 | Actuation accounting test comparing approved target, valid measured flow, and overshoot | PENDING |

## 17.5 ETL, warehouse, and deployment

| SPEC criterion | Required source sections | Test/evidence target (to be created or run) | Status |
|---|---|---|---|
| Airflow runs 15-minute incremental and local-day reconciliation; 10,000-record chunks are bounded, resumable, and idempotent | §§14.1, 16, 17.5 | Scheduled DAG run, memory/chunk evidence, checkpoint-resume and retry count checks | PENDING |
| Chunked processing matches a small equivalent one-batch reference | §14.1, 17.5 | Same-input differential test across chunked and single-batch runs | PENDING |
| Effective-dated configuration and explicit recalculation produce versioned results without overwriting prior facts | §§13–14, 17.5 | Version-change/recalculation test preserving prior result versions | PENDING |
| Warehouse grains, foreign keys, indexes, and required analytical queries are verified | §14.2, 17.5 | Schema constraint/index checks and expected-result SQL query fixtures | PENDING |
| Grafana reads the correct real-time/historical databases and distinguishes provisional/final and recommendation/actual states | §§3.3–3.4, 15, 17.5 | Provisioning/query smoke tests with known SQL rows and label/unit checks | PENDING |
| `docker compose up --build`, health checks, and database initialization are verified | §16, 17.5 | Clean-environment Compose startup and service/database readiness report | PENDING |
| Unit, component, end-to-end live, backfill/reconciliation, and assignment-compliance tests are covered | §§16–17.5 | Test inventory and repeatable suite results linked to individual requirements | PENDING |

## 17.6 Assignment compliance checklist

| SPEC checklist item | Required source sections | Test/evidence target (to be created or run) | Status |
|---|---|---|---|
| Custom Python simulator is the source of all generated data | §§2, 3, 6, 17.6 | Architecture/source lineage review and simulator-origin assertion | PENDING |
| MQTT, bridge, Kafka, Spark Structured Streaming, event-time windows, and real-time alerts are implemented | §§3.1, 9, 17.6 | Live end-to-end run with traceable events and outputs | PENDING |
| MongoDB stores raw live and historical messages | §§3.2–3.3, 17.6 | Live and bulk ingestion count/sample evidence | PENDING |
| MySQL stores master/reference data and isolated star-schema warehouse | §§3.3, 13–14, 17.6 | Database/schema inspection and initialization test | PENDING |
| Pandas batch ETL and DQ handling are orchestrated by Airflow | §§7, 14.1, 17.6 | DAG run and DQ reconciliation evidence | PENDING |
| At least 20 devices and seven days of reproducible history are demonstrated | §§4.1, 6.1–6.2, 17.6 | Device/configuration report and successful seven-day run record | PENDING |
| At least three DQ categories are injected (the SPEC selects all five) | §7.1, 17.6 | Injection summary showing enabled categories and measured outcomes | PENDING |
| Injected, detected, and handled counts are reported | §7.2, 17.6 | DQ reconciliation report with separate counts/rates | PENDING |
| Water-balance recommendations, rain delay, traceable events, and queryable historical results are demonstrated | §§11–14, 17.6 | Scenario trace from telemetry through recommendation and warehouse query | PENDING |
| Grafana provides required live, weather, valve, recommendation, deficit, historical, DQ, and alert views | §§3.4, 15, 17.6 | Provisioned dashboard smoke test against representative source rows | PENDING |
| Local Compose, health checks, persistent configuration, `.env.example`, and setup instructions are provided | §16, 17.6 | Clean-checkout setup following guide and readiness evidence | PENDING |
| Final report, architecture/star-schema diagrams, findings, AI disclosure, and three-member contribution evidence are prepared in an approved later phase | §§17.7, 21 | Rubric-verified deliverable checklist and team-confirmed contribution review | PENDING |

## 17.7 Final report and presentation evidence

The listed report/presentation deliverables are later-phase work. The three names
and capability areas supplied for TICKET-006 do not establish student identifiers,
availability, or explicit confirmation. No rubric details, contributions, results,
findings, or presentation artifacts are inferred here.

| SPEC requirement | Required source sections | Test/evidence target (to be created or run) | Status |
|---|---|---|---|
| Eventual repository deliverables: README, `AGENTS.md`, SPEC, Compose, `.env.example`, docs, source, SQL, tickets, report, slides, demo, and three reflections | §§16, 17.7 | Final repository inventory against approved scope | PENDING |
| Architecture and message-schema diagrams; star-schema design | §§3, 5, 14.2, 17.7 | Reviewed diagrams checked against implemented schemas and flows | PENDING |
| DQ summary with configured/injected/detected/handled counts and rates; signature irrigation challenge results and traceable history | §§7, 12, 14, 17.7 | Report tables/trace linked to measured run artifacts | PENDING |
| At least three data-driven findings and AI-usage disclosure | §17.7 | Report review: findings reproducible from cited data; disclosure present | PENDING |
| Individual contribution evidence and reflection for all three actual team members | §§17.6–17.7, 18 | Confirm identities, availability, and contributions with the team before reviewing each reflection; do not infer missing identifiers | PENDING |
| Presentation deck and demo video or accessible video link | §17.7 | Final artifact/accessibility check | PENDING |

## Exit gate

Do not change a row from `PENDING` until its test/evidence target is run or reviewed,
the result is linked from the target artifact, and a reviewer confirms it against
the cited SPEC sections. Record failures and blockers rather than substituting an
unsupported proxy. In particular, keep the T001 schema/identity dependency, T004
event-time proposal approval, T005 independent review and disposition of
assignment discrepancies, T006 student identifiers and
availability/confirmation, and open DR-15/DR-16 visible; do not treat the
T010 foundation baseline as integrated acceptance.
