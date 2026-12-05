# Implementation ticket index

**Baseline:** the approved [SPEC.md](../SPEC.md)
**Status:** Phase 4 continuation work is authorized by the project owner. Open decision statuses and PR merge controls remain unchanged.
**Assignments:** team-approved primary owners are listed in the ticket index and grouped below.

## Decision register updates

This register records the decisions updated by this synchronization; all other decision statuses remain unchanged.

| Decision | Topic | Status | Rationale |
|---|---|---|---|
| DR-11 | Full-history correction replay | **APPROVED** | User approved deterministic replay from the configured initial simulation state through the current endpoint, with recomputed water balance, soil-corrected deficit, and trigger state, immutable operational history, no retroactive operational events, and atomic bundle publication. |
| DR-14 | Pending recommendation revalidation | **APPROVED** | User approved revalidation against the committed reconciliation bundle; cancel ineligible or dose-invalid pending recommendations as `SUPERSEDED_BY_RECONCILIATION`, otherwise retain the recommendation ID and original 60-second deadline and record revalidation. |
| DR-15 | Spark–Kafka stack and compatibility | **OPEN** | Verification and user approval remain outstanding. |
| DR-16 | FAO-56 inputs, formulas, vectors, and tolerances | **OPEN** | Verification and user approval remain outstanding. |

## Ticket index and dependencies

| ID | Milestone | Ticket | Depends on | Primary owner |
|---|---|---|---|---|
| TICKET-001 | M0 — Decisions | Finalize telemetry schema and identity | — | Akbar Bintang Kusuma |
| TICKET-002 | M0 — Decisions | Select compatible local stack and bridge | — | Akbar Bintang Kusuma |
| TICKET-003 | M0 — Decisions | Verify FAO-56 calculation contract | — | Purnama Ramadhansyah |
| TICKET-004 | M0 — Decisions | Define event-time ordering and finalization | — | Purnama Ramadhansyah |
| TICKET-005 | M0 — Decisions | Verify lecturer rubric against SPEC | — | Akbar Bintang Kusuma |
| TICKET-006 | M0 — Team setup | Record team capabilities and allocate owners | Team roster | Akbar Bintang Kusuma |
| TICKET-007 | M1 — Foundation | Provision Docker Compose platform | 002, 005 | Akbar Bintang Kusuma |
| TICKET-008 | M1 — Foundation | Initialize MongoDB and MySQL data stores | 001, 002, 007 | Gandung Bisma Alvareza |
| TICKET-009 | M1 — Foundation | Implement effective-dated master configuration | 001, 008 | Gandung Bisma Alvareza |
| TICKET-010 | M2 — Simulator | Build deterministic device simulator | 001, 009 | Akbar Bintang Kusuma |
| TICKET-011 | M2 — Data quality | Implement dirty-data injection and validation | 001, 009, 010 | Akbar Bintang Kusuma |
| TICKET-012 | M2 — Live ingestion | Publish MQTT and bridge to Kafka | 002, 007, 010, 011 | Akbar Bintang Kusuma |
| TICKET-013 | M3 — Streaming core | Process event time, dedupe, quarantine, and persist raw | 004, 008, 011, 012 | Purnama Ramadhansyah |
| TICKET-014 | M3 — Streaming outputs | Build window KPIs, soil alerts, and rain state | 004, 008, 013 | Purnama Ramadhansyah |
| TICKET-015 | M3 — ET calculations | Implement hourly provisional and daily final ET₀ | 003, 004, 009, 013 | Purnama Ramadhansyah |
| TICKET-016 | M4 — Water model | Implement water balance and soil correction | 004, 009, 013, 015; shared event contract | Purnama Ramadhansyah |
| TICKET-017 | M4 — Irrigation logic | Implement recommendation and rain-suppression lifecycle | 004, 009, 014, 016 | Purnama Ramadhansyah |
| TICKET-018 | M4 — Actuation | Implement deterministic operator and simulated valve | 010, 014; shared event contract; 017 for integration only | Akbar Bintang Kusuma |
| TICKET-019 | M5 — Historical data | Generate and idempotently bulk-load seven-day raw data | 008, 009, 010, 011 | Gandung Bisma Alvareza |
| TICKET-020 | M5 — Warehouse | Create star-schema dimensions and facts | 001, 008, 009 | Gandung Bisma Alvareza |
| TICKET-021 | M5 — Warehouse ETL | Build chunked Airflow/Pandas incremental ETL | 015, 016, 018, 019, 020 | Gandung Bisma Alvareza |
| TICKET-022 | M5 — Reconciliation | Reconcile late data with versioned historical results | 004, 019, 020, 021 | Gandung Bisma Alvareza |
| TICKET-023 | M6 — Dashboard | Provision Grafana real-time and historical views | 007, 014, 015, 016, 018, 020, 021, 022 | Gandung Bisma Alvareza |
| TICKET-024 | M6 — Integration | Verify end-to-end acceptance and reproducibility | 007–023, 005 | Akbar Bintang Kusuma |
| TICKET-025 | M6 — Delivery | Complete project documentation and final evidence | 006, 024 | Gandung Bisma Alvareza |

The three TICKET-006 member names and capability areas have been supplied. Student identifiers and explicit availability/confirmation remain outstanding; TICKET-006 is not on the technical critical path. TICKET-001–006 cover the six original SPEC open decisions; implementation tickets that depend on them must not bypass those decisions.

## SPEC traceability

| SPEC section | Ticket coverage |
|---|---|
| §1, §18 — decision status and open decisions | TICKET-001–006 |
| §2 — objectives, scope, non-functional requirements | TICKET-005, 007, 024, 025 |
| §3 — architecture, storage, dashboard | TICKET-002, 007, 008, 012–015, 019–023 |
| §4 — devices, site, crop | TICKET-009, 010, 015–017 |
| §5 — telemetry and message requirements | TICKET-001, 009–013, 019–020 |
| §6 — simulator scale and reproducibility | TICKET-009, 010, 018–019, 024–025 |
| §7 — data quality, validation, late data | TICKET-001, 010–013, 019, 022 |
| §8 — event time, freshness, local calendar | TICKET-004, 010, 013–017, 022 |
| §9 — streaming KPIs, alerts, rain state | TICKET-013–014, 017–018 |
| §10 — ET₀, ETc, daily aggregation | TICKET-003, 009, 015–017, 021–022 |
| §11 — soil-water state and correction | TICKET-004, 009, 016–017, 021–022 |
| §12 — recommendations, operator, actuation | TICKET-014, 016–018, 021–024 |
| §13 — master-data versioning | TICKET-009, 016–017, 020–022 |
| §14 — historical ETL and warehouse | TICKET-019–022 |
| §15 — Grafana | TICKET-023 |
| §16 — deployment and constraints | TICKET-002, 007–008, 012–013, 021, 023–025 |
| §17 — acceptance and testing | TICKET-005, 010–025 |
| §19–21 — assumptions, risks, change control | TICKET-001–006, 009–025; approval gate above |

## Milestones and implementation order

1. **M0 — Decisions and team setup:** resolve the SPEC's telemetry/identity, stack, FAO-56, and event-time open decisions; audit the lecturer rubric from the supplied course materials when its source files are available in the workspace. Collect the remaining student identifiers and explicit member confirmations.
2. **M1 — Foundation:** provision the local services, persistent storage, database initialization, and versioned master configuration.
3. **M2 — Simulator and ingress:** produce deterministic device telemetry and DQ variants, then demonstrate MQTT QoS 1 → bridge → Kafka.
4. **M3 — Streaming and ET:** establish event-time correctness, raw persistence, window KPIs, alerts, and independently validated provisional/final ET₀ calculations.
5. **M4 — Water and irrigation:** implement the event-time water state, five-minute sensor correction, recommendation/deferred-trigger lifecycle, operator decisions, and safe simulated actuation.
6. **M5 — Historical path:** create the seven-day simulator bulk import, warehouse schema, chunked ETL, and versioned late-data reconciliation.
7. **M6 — Integration and delivery:** provision Grafana, run the live/backfill acceptance suite, and complete reproducibility and reporting evidence.

### Critical path

1. **Live pipeline:** TICKET-001/002/004/005 → 007 → 008 → 009 → 010 → 011 → 012 → 013.
2. **Streaming outputs and irrigation:** TICKET-013 → 014; independently, TICKET-003/004/009/013 → 015 → 016 → 017. TICKET-017 also waits for TICKET-014. TICKET-018 can be implemented in parallel after TICKET-010, TICKET-014, and shared contract approval; its recommendation-to-actuation integration waits for TICKET-017.
3. **Historical and dashboard path:** TICKET-008/009/010/011 → 019; TICKET-001/008/009 → 020; TICKET-015/016/018/019/020 → 021 → 022 → 023 → 024.
4. **Delivery:** TICKET-024 and TICKET-006 → TICKET-025.

In parallel after their prerequisites:

- TICKET-003 must finish before ET₀ implementation; it is a correctness gate, not optional research. Approved numeric reference vectors and tolerances are required before TICKET-015 is independently testable.
- TICKET-014 can proceed after TICKET-004, the streaming core, and database setup.
- TICKET-019 can proceed after the simulator/master-data work and feeds TICKET-021.
- TICKET-020 can proceed in parallel with the stream and water-model work after its dependencies.
- TICKET-016 and TICKET-018 both require the approved irrigation-event contract before either implementation begins; neither implementation blocks the other. TICKET-018 produces measured events and TICKET-016 consumes them. TICKET-017 gates only TICKET-018's end-to-end recommendation integration.
- TICKET-023 waits for TICKET-022 so reconciled and superseded results are available to its historical panels.
- TICKET-006 can collect the remaining identifiers and confirmations without blocking technical work; preserve approved ticket ownership.

## Primary owner assignment summary

| Primary owner | Tickets |
|---|---|
| Akbar Bintang Kusuma | TICKET-001, 002, 005, 006, 007, 010, 011, 012, 018, 024 |
| Purnama Ramadhansyah | TICKET-003, 004, 013, 014, 015, 016, 017 |
| Gandung Bisma Alvareza | TICKET-008, 009, 019, 020, 021, 022, 023, 025 |

TICKET-001–006, 024, and 025 require team-wide review or coordination. Use feature branches and PR review so each member has visible, explainable contributions.

## Cross-cutting risks and blockers

- **FAO-56 correctness:** TICKET-003 must establish authoritative hourly/daily formulas and test vectors before TICKET-015. Missing formula inputs or unsupported conversions block ETc and downstream irrigation work.
- **Event-time semantics:** TICKET-004 must settle ordering, finalization, and correction behavior before stateful Spark windows, freshness, rain holdoff, water-balance replay, or late-data reconciliation are considered complete.
- **Water-balance reconciliation:** daily final ET₀ replaces provisional accumulation through a versioned recomputation. Model state, sensor correction, actual delivery, and configuration versions must not be silently mixed.
- **Seven-day backfill:** the default dataset contains about 12.1M logical messages. Bulk import, indexed pagination, 10,000-record Pandas chunks, resumable checkpoints, and idempotent upserts must be tested without loading the complete dataset into memory.
- **Mongo event-time retention:** the 30-day horizon uses an explicit simulated event-time cutoff. Historical backfill/replay behavior and the physical cleanup mechanism must be tested; native MongoDB TTL is not presumed to implement simulated event time.
- **Rubric source access:** the coordinator confirms `RUBRIK.md` exists in the course materials, but `RUBRIK.md` and `TOPIK-3.md` are not present in the current workspace; TICKET-005 remains a release-scope gate until audited.
- **Resource limits:** the full local stack may exceed lecturer-machine resources. Validate the composed system and backfill on a representative machine before final delivery.

## Continuation and decision gate

The project owner has authorized continuation of Phase 4 work sequentially,
including review and correction of the existing partial workstreams. Ticket
dependencies guide safe sequencing and integration; they do not prevent
independent foundation work from proceeding. A partial foundation must not be
reported as a completed ticket or integrated behavior.

This authorization does not change any **OPEN** decision, approve a proposal,
or authorize silent changes to the SPEC, ticket scope, or ownership. Surface
contradictions and preserve them as blockers until an authorized project
decision resolves them. PRs still require review; this authorization is not
permission to merge them automatically.
