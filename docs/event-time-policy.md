# Event-Time Ordering and Finalization Policy

**Status:** Implementation policy; project-owner authorization recorded 2026-12-05.
**Ticket status:** Decision recorded for implementation (M0); downstream code and integration tests remain required.

This document defines the event-time policy for TICKET-004 and downstream
implementations. It does not claim that Spark or water-balance integration is
already implemented. DR-11 and DR-14 remain approved integration constraints;
the project owner authorized the remaining ordering/finalization choices on
2026-12-05.

## 1. Canonical event key

Every state-changing event must be orderable from immutable event data using:

```text
event_key =
  (event_timestamp_utc,
   precedence_rank,
   stable_entity_key,
   message_id_or_event_id,
   result_version)
```

Rules:

- `event_timestamp_utc` is the primary key.
- UTC timestamps are normalized before ordering.
- Processing time and ingestion time are never ordering keys.
- `precedence_rank` resolves events from different devices or state machines
  that share the same event timestamp.
- `stable_entity_key` is the smallest deterministic key for the entity, such
  as `(zone_id, device_id, alert_type)`.
- `message_id` deduplicates telemetry; state events use a stable event ID.
- `result_version` breaks a duplicate correction/recalculation tie and never
  replaces the primary event key.
- Sort the remaining key in lexicographic ascending order.

No persisted runtime trigger state participates in replay. Backfill and live
processing must produce the same logical ordering for the same immutable input,
configuration versions, and result identities.

## 2. Event-time interval convention

The project uses the SPEC §5.2 interval-end convention:

```text
timestamp t represents (t - interval_duration_seconds, t]
```

At the default 1 Hz cadence, timestamp `t` represents exactly
`(t - 1 second, t]`. Interval membership is based on the end timestamp. A
message at a local/hour or local/day boundary belongs to the interval ending at
that timestamp and is grouped with the preceding local period.

Out-of-order arrival does not change the event timestamp or interval assignment.
Missing intervals remain gaps; they are never assigned a neighboring value or
zero.

## 3. Equal-timestamp precedence

The following precedence ranks are ascending application order. Events with the
same rank use their deterministic tie key.

| Rank | Event class | Behavior at the timestamp |
|---:|---|---|
| 10 | Effective-dated configuration boundary | Apply the start-inclusive/end-exclusive configuration version before any stateful calculation. |
| 20 | Normalization, validation, deduplication | Reject/quarantine invalid records; deduplicate by `message_id`; only valid retained fields participate. |
| 30 | Freshness and weather/rain state | Update weather freshness, uncertain-rain state, active rain, and 30-minute holdoff. |
| 40 | Soil measurements and valve/flow telemetry | Process soil observations and valve/flow intervals only after validity and weather state are established for the timestamp. |
| 50 | Completed hourly ET/ETc | Materialize only a completed qualifying Asia/Jakarta hour. |
| 60 | Five-minute soil correction | Apply after the fixed boundary snapshot and valid soil readings for the boundary are finalizable. |
| 70 | Water-balance interval update | Apply the effective ETc/rain/actual-irrigation inputs chronologically. |
| 80 | Recommendation and deferred-trigger state | Process crossings, rearming, rain/holdoff/weather deferral, and capacity checks. |
| 90 | Operator decision | Process only a recommendation whose 60-second event-time deadline has elapsed. |
| 100 | Actuation state and valve close/open | Apply approved actuation, rain/uncertainty interruption, timeout interruption, or completion close. |

This precedence makes configuration, safety state, measured inputs, soil
correction, and demand updates deterministic. It does not let processing time
or Kafka partition order change the result.

### 3.1 Specific tie-breaking

- **Configuration boundary:** rank 10; start-inclusive versions win for the
  exact timestamp. When a new version starts at `t`, the previous version is
  end-exclusive at `t`.
- **Weather/rain:** rank 30; confirmed rain is derived only from valid,
  deduplicated rain observations. A rain event at `t` blocks new demand or
  actuation at `t` and immediately closes active actuation under the safety
  policy.
- **Valve/flow:** rank 40; process interval flow only while the valve state
  is open for that interval. Rank 30 rain or uncertainty before rank 40 flow
  prevents same-timestamp rain from counting as open-interval delivery.
- **Hourly ET/ETc:** rank 50; the hourly result becomes eligible only after
  the local hour is complete and coverage passes. It is not a daily final value.
- **Soil correction:** rank 60; corrections occur at fixed Asia/Jakarta
  five-minute boundaries and use the boundary's final accepted soil snapshot.
- **Water balance:** rank 70; ETc, effective rainfall, and actual measured
  irrigation are applied once per deterministic interval after each input is
  resolved.
- **Recommendations:** rank 80; a zone may have one active recommendation.
  Upward crossing remains the only creation trigger; same-timestamp re-evaluation
  uses the current corrected deficit and safety state.
- **Operator and valve:** ranks 90 and 100; stable recommendation ID and seed
  determine the scripted decision; no wall-clock delay or processing-order
  randomness is used.

## 4. Watermark, allowed lateness, and finalization

The simulation/event-time clock is authoritative.

For a pipeline that has observed maximum event timestamp `M`:

```text
watermark = M - 120 seconds
```

The default allowed lateness is 120 seconds. It may be configured, but the
policy must preserve explicit version and threshold metadata.

### 4.1 Late-record classification

A valid, deduplicated record is accepted late if:

```text
record.event_timestamp >= watermark
```

and its target window/state is not already finalized.

A record is beyond the watermark if:

```text
record.event_timestamp < watermark
```

It is routed to `LATE_DATA_QUARANTINE`, preserving raw payload, event timestamp,
ingestion timestamp, reason, device/zone, and deduplication identity. It is not
included in a real-time window that is already finalized.

An exactly 120-second-old record is not beyond the watermark at the equality
boundary. It is accepted only while an affected eligible target remains open.

### 4.2 5-minute and 30-minute windows

For window `W=[start,end)`:

- updates are eligible until simulated `M >= end + 120 seconds`;
- at `M >= end + 120 seconds`, finalize the window with a deterministic
  snapshot;
- accepted-late records with event timestamps satisfying the watermark rule
  may update the window before this finalization point;
- after finalization, a record for the window is beyond-finalized or
  reconciliation-only; do not mutate the published window silently.

A 5-minute window and a 30-minute window finalize independently. The 90%
coverage rule is evaluated on the finalized/reconciled window snapshot.

### 4.3 Hourly and daily ET/ETc

- Local hours and days use `Asia/Jakarta` calendar boundaries.
- The completed local hour is eligible for provisional ET₀/ETc at
  `M >= hour_end + 120 seconds`.
- Before finalization, valid accepted-late weather/measurement intervals may
  update hourly aggregates and provisional ET₀/ETc.
- After hourly finalization, corrections are reconciliation outputs with a new
  version and are not silent mutations.
- A daily final is calculated independently after the local day closes and
  eligible late reconciliation is complete for the day. It is never copied from
  a provisional hourly sum.
- DR-16 formulas and tolerance remain independent OPEN decisions. This policy
  determines only ordering, finalization, and result lineage.

## 5. Fixed-boundary soil correction

A soil-observation correction is scheduled for each fixed five-minute
`Asia/Jakarta` event-time boundary.

- Collect valid, fresh, deduplicated readings for each assigned soil sensor.
- Produce a candidate correction using the ranking and state rules in §3.
- Accepted-late readings may improve the candidate snapshot until the boundary
  is finalizable under the 120-second allowed-lateness rule.
- Publish a finalized correction once; retries with the same zone/correction
  timestamp use the same idempotency key and produce no duplicate correction.
- A corrected deficit is visible to the water-balance and recommendation state
  at rank 60/70/80 in deterministic replay.
- A correction after finalization requires a versioned replay/reconciliation;
  it does not overwrite prior correction facts.

Missing sensor readings do not invent values. Both/one/neither fresh-sensor
rules remain those in SPEC §11.3.

## 6. Reconciliation and version lineage

Records beyond the watermark are quarantined. Reconciliation may validate and
deduplicate them, but must not silently overwrite prior current results.

A reconciliation result must preserve:

- original and corrected value lineage;
- event timestamp and reconciliation execution time;
- result version/configuration version;
- coverage and DQ reasons;
- previous result status and supersession state;
- affected window/hour/day/zone entities.

The same logical replay must produce the same result version lineage for the
same immutable inputs. Chunk boundaries, restart order, and processing-time
arrival order must not change the logical result.

## 7. Delivery-correction replay integration (DR-11)

An eligible late delivery correction is handled through the approved DR-11
full-zone-history replay:

1. Identify the zone and correct delivery set.
2. Rebuild chronologically from the configured initial simulation state through
   the current simulation endpoint.
3. Do not begin from persisted runtime deficit, surplus, trigger, or
   recommendation state.
4. Recompute water balance and fixed five-minute soil corrections using event-time
   effective configuration.
5. Recompute trigger/deferral state analytically and without retroactive
   operational events.
6. Prepare the corrected delivery, dependent balance/correction facts,
   reconstructed trigger state, and DR-14 pending-recommendation revalidation
   as one bundle.
7. Publish atomically; failed publication leaves the preceding bundle current.

The replay preserves previously emitted recommendations, decisions, actuation,
valve events, and audit facts as immutable history. Historical crossings update
analytical eligibility only and do not emit retroactive operational events.

## 8. Pending-recommendation revalidation integration (DR-14)

If a committed reconciliation bundle exists while a recommendation is pending:

- revalidate against corrected deficit, safety state, effective configuration,
  block area, and current modeled available storage;
- cancel as `SUPERSEDED_BY_RECONCILIATION` if the dose is no longer eligible or
  the original dose exceeds the valid current dose cap;
- preserve recommendation ID and original 60-simulated-second deadline if the
  recommendation remains eligible and its original dose remains valid;
- record the revalidation outcome.

DR-14 never changes an already-completed decision or physical actuation.

## 9. Example traces

### Trace A — equal timestamp: configuration, rain, soil, and flow

At `2026-12-01T12:00:00Z`:

1. A configuration version starts and is effective from this timestamp.
2. Valid rain is confirmed at rank 30.
3. Rain closes active actuation under uncertainty/rain safety.
4. A soil reading and valve/flow record share rank 40 and are sorted by their
   stable keys.
5. A fixed soil correction at rank 60 uses the accepted soil snapshot.
6. The water balance at rank 70 applies effective-rainfall and only the
   valid delivered flow permitted before the interruption.
7. Recommendation evaluation occurs at rank 80 and any existing crossing
   remains subject to the rain block.

The result is identical on replay.

### Trace B — one record late within the 120-second grace

At `M=12:35:00Z`, `watermark=12:33:00Z`.

- A valid record for `12:34:50Z` is within-late and may update its open
  eligible window/state.
- A valid record for `12:32:59Z` is beyond the watermark and is quarantined.
- A record exactly at `12:33:00Z` is within the equality boundary, but is
  accepted only if its target window/state remains open.

Processing the trace twice in a different arrival order yields the same
classification and result.

### Trace C — 5-minute window finalization

Window `[12:00:00Z,12:05:00Z)`.

- Maximum seen event time reaches `12:07:00Z`; the window is finalized.
- A record inside the window timestamp range but arriving afterward is not used
  to silently rewrite the already-published window.
- Reconciliation can publish a versioned corrected window only if validation
  succeeds and lineage is preserved.

### Trace D — simultaneous hourly ET, soil correction, and irrigation

At local hour boundary `13:00:00`:

1. Apply an effective configuration if it starts there.
2. Finalize applicable hourly weather/ET/ETc state at rank 50.
3. Apply five-minute correction at rank 60 if the boundary is a correction
   boundary.
4. Apply interval rainfall/flow and water balance at rank 70.
5. Evaluate/re-arm recommendation triggers at rank 80.

No implementation may substitute the daily ET₀ for the hourly provisional
ET/ETc. The two outputs use distinct FAO-56 time-step methods under the
resolved DR-16 contract.

### Trace E — eligible delivery correction replay

An actually delivered volume is corrected for zone Z.

1. Start replay at the configured initial state.
2. Rebuild water balance and five-minute corrections through the current endpoint.
3. Reconstruct trigger state chronologically.
4. Revalidate a pending recommendation under DR-14.
5. Commit corrected delivery, dependent facts, trigger state, and revalidation
   atomically.

The same replay starting from two different persisted runtime trigger states
must produce identical reconstructed histories and current trigger state.
The replay must not generate retroactive recommendations or actuation events.

## 10. Acceptance trace matrix

| Scenario | Expected outcome |
|---|---|
| Same timestamp rain and recommendation | Rain/weather state at rank 30 prevents rank 80 recommendation or defers it; no out-of-order wall-clock effect. |
| Same timestamp config and ET | Rank 10 applies config before rank 50 ET/ETc or rank 60 correction. |
| Record age exactly 120 seconds | Accepted if target is open and `event_timestamp >= watermark`; final target receives no silent update after closure. |
| Record older than 120 seconds | `LATE_DATA_QUARANTINE`; excluded from finalized live state. |
| 5-minute/30-minute window duplicate | Deduplicate once by `message_id`; coverage counts no duplicate. |
| Five-minute correction duplicate/replay | Same zone/boundary idempotency key; one current correction. |
| Hourly values exist but daily required coverage fails | Preserve the qualifying hourly provisional values; publish no daily final ET₀ and record the coverage failure. |
| Delivery correction replay | Atomic bundle only; previous bundle remains current on failure. |
| Pending recommendation reconciliation | DR-14 cancel or preserve ID/deadline exactly as revalidation rules require. |

## 11. Open approval points

The project owner authorized this policy on 2026-12-05. Remaining verification
is implementation work, not an unresolved design approval:

- TICKET-013/014 must test event ordering, coverage, watermarks, and finalization.
- TICKET-015/016 must consume the same event-time ordering and configuration
  boundary rules.
- TICKET-022 must publish reconciliation versions atomically and retain prior
  results.
- Result versions are monotonically increasing integers scoped to a result
  key; `current_result` is a pointer updated in the same MySQL transaction as
  the new bundle. A failed transaction leaves the prior pointer unchanged.

The selected transaction boundary is one zone/reconciliation bundle in the
`irrigation_realtime` database. Historical warehouse publication records the
same bundle ID and becomes current only after the realtime bundle commits.
Cross-database partial publication is never presented as current; retries
resume by bundle ID and idempotent result keys.
