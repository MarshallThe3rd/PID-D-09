# Open-Field Irrigation System — Specification

| | |
|---|---|
| Course | Pengolahan dan Integrasi Data (PID) |
| Topic | Topic 3B — Open-Field Irrigation |
| Project repository | `PID-D-09-TugasAkhir/PID-D-09` |
| Status | Implementation baseline; project-owner authorization recorded 2026-12-05 |
| Implementation authorization | Granted by the project owner in this session |

## 1. Decision and requirement status

This specification distinguishes:

- **Confirmed requirement:** explicitly approved during GRILL.
- **Configurable simulation assumption:** an approved default for the reproducible demonstration; not a universal agricultural or physical measurement.
- **Resolved implementation decision:** selected under project-owner authorization and recorded with its rationale in §18 and `docs/adr/`.
- **Unresolved external input:** information not available to the project, such as the W1/W3/W5 item checklist or student identifiers; do not invent it.
- **Risk:** a concern requiring validation during detailed design and implementation.

Technical implementation choices from the original §18 list are resolved for
this implementation. External rubric and roster inputs that were not supplied
remain explicit unknowns. Assumptions are versioned where they affect derived
results and do not claim to represent additional lecturer requirements.

## 2. Project overview

The project is a locally deployable, simulated open-field irrigation system. A custom Python simulator produces all telemetry. The system demonstrates a live MQTT/Kafka/Spark pipeline, raw-data storage, data-quality detection and handling, event-time analytics, an ET-based water-balance model, advisory irrigation recommendations, simulated operator and valve events, scheduled Pandas ETL, a MySQL star-schema warehouse, and Grafana dashboards.

No physical hardware or paid cloud service is required. The demonstration must be reproducible on a lecturer's computer. Site, crop, soil, and flow parameter values are simulation assumptions rather than claims about an actual farm; device counts and assignments are approved project requirements.

### 2.1 Objectives

1. Demonstrate the required data integration and processing technologies with simulator-generated data.
2. Detect, report, and handle each deliberately injected dirty-data category.
3. Produce traceable real-time zone KPIs, soil alerts, irrigation recommendations, and simulated valve outcomes.
4. Estimate reference evapotranspiration (ET₀), derive maize crop evapotranspiration (ETc), and maintain a per-zone soil-water balance.
5. Build an idempotent, backfillable warehouse and make historical results queryable in Grafana.
6. Make the complete local stack and default seven-day dataset reproducible.

### 2.2 Scope and priorities

- **P0:** Mandatory assignment requirements and the approved decisions in this document.
- **P1:** Reliable integration, deterministic operation, and reproducible local deployment.
- **P2:** Focused tests, documentation, data-quality evidence, and presentation support.
- **P3:** Optional enhancements only after P0–P2 pass.

Machine learning, physical-device support, paid services, and complex UI customization are out of scope unless later approved.

### 2.3 Non-functional requirements

- **Reproducibility:** Identical configuration, seed, effective-dated master data, and event-time input produce identical logical outputs during simulation, replay, and backfill.
- **Idempotency:** Retries, repeated imports, Spark replay, Airflow retries, and resumable chunks do not double-count messages, water, recommendations, alerts, or facts.
- **Data integrity:** Preserve immutable raw payloads, validate units/ranges explicitly, and retain provenance for normalized and derived values.
- **Bounded resource use:** Generate historical data through the bulk path and process it in bounded Pandas chunks; do not materialize the full seven-day dataset in memory.
- **Time correctness:** Use event time for freshness, windows, crop age, rain holdoff, water balance, and reproducible simulation decisions; keep processing time as separate operational metadata.
- **Auditability:** Preserve configuration versions, source message IDs, DQ outcomes, lifecycle events, and versioned corrections.
- **Local operation:** Run without hardware or paid cloud services using the approved local Docker Compose workflow.
- **Security and persistence:** Keep credentials out of source control; use persistent local service configuration without committing database volumes or virtual environments.
- **Observability:** Expose coverage, freshness, quarantine, injection/detection/handling counts, and operational lifecycle states in queryable outputs and dashboards.

## 3. System architecture

### 3.1 Live telemetry path

```text
Python Simulator
  -> MQTT topic irrigation/telemetry (QoS 1)
  -> MQTT-to-Kafka bridge
  -> Kafka topic irrigation.telemetry (key: device_id)
  -> Spark Structured Streaming
       -> MongoDB raw telemetry
       -> MySQL irrigation_realtime
       -> event-time aggregations, alerts, water balance, recommendations
```

The live pipeline must be demonstrated independently. QoS 1 provides at-least-once delivery, not exactly-once processing. Application-level idempotency uses `message_id`.

### 3.2 Historical backfill path

```text
Python Simulator
  -> deterministic bulk export for configured event-time range
  -> MongoDB bulk ingestion of immutable raw telemetry
  -> Airflow/Pandas extraction and transformation
  -> MySQL irrigation_warehouse
```

Historical backfill does not have to replay all 12.096 million nominal messages through MQTT, Kafka, and Spark. It must nevertheless use the same simulator configuration, logical schema, deterministic identity, validation, normalization, deduplication, dirty-data rules, and data-quality accounting. Bulk import must not make historical data cleaner than live data.

Airflow/Pandas uses MongoDB raw telemetry and `irrigation_master` as the authoritative historical inputs. Spark's outputs in `irrigation_realtime` support live monitoring; they are not the source of truth for reconstructing historical warehouse facts.

### 3.3 Storage responsibilities

One local MySQL service hosts three separate databases:

| Database | Responsibility |
|---|---|
| `irrigation_master` | Effective-dated device, zone, crop, soil, simulation, and policy configuration |
| `irrigation_realtime` | Idempotent live window aggregates, operational alerts, recommendations, decisions, and actuation state |
| `irrigation_warehouse` | Historical star-schema dimensions and facts |

MongoDB stores immutable raw telemetry from both live and bulk paths, plus separate ingestion/DQ metadata. It must not silently rewrite the original telemetry payload. Raw telemetry retention defaults to 30 days using the original event timestamp, not ingestion time, with a TTL index or equivalent reliable expiration mechanism. The seven-day backfill and its required validation/reconciliation must complete before eligible records can expire. Keep DQ summaries and injection/detection statistics independently of raw-record expiry. Do not apply this TTL policy to master data, warehouse facts, or recommendation/alert lifecycle records.

### 3.4 Dashboard

Grafana is the only dashboard framework. Use `irrigation_realtime` for live panels and `irrigation_warehouse` for historical analytics. Provision data sources and dashboards reproducibly and keep their configuration version-controlled.

## 4. Device and domain model

### 4.1 Zones, blocks, and devices

There are six agricultural zones, each corresponding one-to-one with an agricultural block. Each zone has:

- Two soil sensors measuring `moisture_pct` (% VWC) and `soil_temp_c` (°C).
- One irrigation valve measuring `valve_open` and `flow_lpm`.

There are 12 soil sensors and 6 valves. The two weather stations are shared resources:

| Weather station | Assigned zones |
|---|---|
| Station 1 | Zones 1, 2, and 3 |
| Station 2 | Zones 4, 5, and 6 |

The simulator must maintain this fixed mapping. Every zone uses its assigned station for environmental inputs, ET calculations, rainfall decisions, and weather-uncertainty suppression. The blocks are assumed to form two nearby groups of three solely for this simulation.

The 12 soil sensors are assigned across the three Topic 3B depths with four
sensors per depth. Each zone has two sensors at different depths:

| Zone | Sensor A depth | Sensor B depth |
|---|---:|---:|
| 1 | 10 cm | 30 cm |
| 2 | 10 cm | 60 cm |
| 3 | 10 cm | 30 cm |
| 4 | 10 cm | 60 cm |
| 5 | 30 cm | 60 cm |
| 6 | 30 cm | 60 cm |

This balanced mapping is a simulation assumption chosen to cover all three
required depths with exactly 12 devices. The zone KPI continues to use the
SPEC-defined arithmetic mean of the two sensor readings; it does not claim
that measurements at different depths are interchangeable in field agronomy.

All six blocks use the maize crop and shared default crop parameters. Device
IDs and shared-weather zone assignments are defined in
[`docs/message-schema.md`](docs/message-schema.md).

### 4.2 Simulated site and crop

| Parameter | Default | Status |
|---|---:|---|
| Location | Malang, East Java, Indonesia | Simulation assumption |
| Latitude | −7.9666° | Simulation assumption |
| Elevation | 500 m above sea level | Simulation assumption |
| Wind measurement height | 2 m (u₂) | Simulation assumption |
| Crop | Maize (corn), all zones | Simulation assumption |
| Planting date | 2026-11-01, Asia/Jakarta | Configurable default |
| Block area | 10.0 m² per zone | Configurable default |

Crop age is calculated from simulated event time, never from machine wall-clock time. All six zones use the same planting date by default. Configuration changes are versioned and effective-dated.

### 4.3 Crop stages, Kc, and effective root depth

Elapsed crop days are counted from Day 0 at the configured planting date. The crop is active from Day 0 through Day 119 inclusive. Beginning on Day 120, mark the cycle `COMPLETED` and the crop inactive: stop crop ETc-based irrigation demand and new crop irrigation recommendations, but continue telemetry, validation, operational monitoring, and soil alerts. Do not automatically start another crop cycle; a new planting date and configuration require explicit setup. Preserve historical crop and calculation records.

| Stage | Crop days | Kc behavior | Effective root depth |
|---|---:|---|---|
| Initial | 0–20 | Constant 0.30 | Constant 0.20 m |
| Development | 21–55 | Linear increase 0.30 → 1.20 | Linear increase 0.20 → 0.80 m |
| Mid-season | 56–95 | Constant 1.20 | Linear increase 0.80 → 1.00 m |
| Late-season | 96–119 | Linear decrease 1.20 → 0.60 | Constant 1.00 m |

The three reference Kc values, stage boundaries, planting date, and root-depth curve are stored as configurable master data, not hardcoded in application logic. Values are representative FAO-56 maize simulation parameters and may require local adjustment in real agricultural use.

## 5. Telemetry and message requirements

### 5.1 Common message semantics

Every logical telemetry message includes the required metadata:

- Stable `message_id`
- `device_id`
- `device_type` (`soil_sensor`, `weather_station`, or `irrigation_valve`)
- `zone_id` as appropriate to the device schema
- Event `timestamp`
- Device-specific `data`
- Separate ingestion timestamp and interval duration metadata

The canonical envelope, IDs, shared-weather mapping, representation indicators,
and deterministic identity contract are defined in
[`docs/message-schema.md`](docs/message-schema.md) and resolved in §18.

The canonical simulator event timestamp and ingestion timestamp are timezone-aware ISO 8601 UTC strings with a `Z` suffix. The original timestamp representation is retained if a dirty-format variant is injected. Normalize supported representations to UTC internally before validation-dependent calculations, deduplication, freshness checks, windowing, and persistence. Convert to `Asia/Jakarta` for local calendar boundaries, reporting, and crop-date calculations.

`message_id` is the canonical idempotency key across MQTT/Kafka processing,
MongoDB, Spark, ETL, and warehouse loads. It is a UUIDv5 over the documented
identity version, generation profile, seed, device ID, canonical event
timestamp, and interval duration. Retries preserve the ID; distinct logical
records receive distinct IDs. Missing or malformed IDs are quarantined.
Ingestion and processing timestamps are operational metadata and are excluded
from the identity. The exact serialization is specified in
[`docs/message-schema.md`](docs/message-schema.md).

### 5.2 Nominal sampling and interval convention

- Default cadence: one message per simulated second per device; approximately 20 messages/second total.
- `interval_duration_seconds = 1.0` by default and is configurable.
- A message timestamp marks the interval end. At 1 Hz, timestamp `t` represents `(t − 1 second, t]`.
- Missing messages are coverage gaps; do not extend neighboring intervals or assume an absent measurement is zero.
- Preserve event time, ingestion time, and processing time separately. Simulation-time decisions never use machine wall-clock time.

### 5.3 Device measurements and units

| Device type | Measurements | Canonical units and meaning |
|---|---|---|
| Soil sensor | `moisture_pct`, `soil_temp_c` | VWC percent by volume; °C |
| Weather station | `air_temp_c`, `humidity_pct`, `wind_ms`, `rain_mm`, `solar_wm2` | °C; %; m/s; interval rainfall increment in mm; W/m² |
| Irrigation valve | `valve_open`, `flow_lpm` | Boolean state; interval-average L/min |

`rain_mm` is the non-negative precipitation amount during that message's interval, not a cumulative gauge. `flow_lpm` is the average flow during the interval ending at the timestamp. If the valve is closed, interval irrigation volume is zero. Positive flow while reported closed is an operational anomaly, retained for DQ reporting.

Per-interval volume is:

```text
interval_volume_liters = flow_lpm * interval_duration_seconds / 60
```

Deduplicate before summing rainfall or integrating flow. Preserve original values, interval duration, valve state, and computed volume for traceability.

## 6. Simulator, scale, and reproducibility

### 6.1 Default historical period

The configurable default backfill interval is:

```text
start inclusive: 2026-11-27T00:00:00+07:00
end exclusive:   2026-12-04T00:00:00+07:00
timezone:        Asia/Jakarta
```

This is seven complete local calendar days. With 20 devices at one logical message per second, the expected nominal logical-record count before duplicate retransmission injection is:

```text
20 * 7 * 86,400 = 12,096,000 messages
```

The simulator must support reproducible accelerated bulk generation for that period. Historical event timestamps remain within the configured half-open interval. Repeated backfills are idempotent.

### 6.2 Deterministic generation

- Default random seed: `42`, configurable for experiments.
- Use deterministic generation for normal telemetry variation, all dirty-data injection choices, flow variation, and operator decisions.
- Given the same seed, configuration version, planting date, and event-time period, regenerate the same logical telemetry records, message IDs, and dirty-data selections.
- Do not use wall-clock time, runtime randomness, nondeterministic iteration order, or a run ID as input to deterministic logical identity.
- The default simulated operator uses seed `42`; its decision is keyed by recommendation identity.
- The default generation profile uses deterministic diurnal temperature, humidity,
  wind, and solar cycles. Soil VWC evolves from its prior state through ETc,
  valid effective rainfall, and actual delivered irrigation; it is not sampled
  independently each second. Profile constants and all random variation are
  versioned and recorded with the run.
- A default rain event is generated on each simulated day at a stable,
  seed-derived local time, with a bounded duration and intensity. This is a
  synthetic coverage assumption, not a local weather claim. Simulator-driven
  valve state remains closed unless a deterministic operator/actuation event
  authorizes opening it; rain and irrigation response can be tested using
  explicitly scripted event inputs.
- For the default demonstration profile, daily air temperature follows a
  smooth cycle with a 22 °C nighttime baseline and 31 °C daytime peak,
  relative humidity varies inversely within 55–95%, wind varies smoothly
  within 0.3–4.0 m/s, and solar irradiance follows a daylight bell curve
  peaking at 850 W/m². These are configurable synthetic values, not farm
  observations.

### 6.3 Flow simulation defaults

- Normal nominal open-valve flow: 10.0 L/min.
- Configurable deterministic variation: ±10% by stable interval identity (normal generated range 9.0–11.0 L/min).
- Normal operating range: 0–20 L/min.
- Provisional configurable hard valve capacity: 100 L/min.
- A closed valve normally reports zero flow.
- Dirty-data injection is separate from normal deterministic variation.

## 7. Data quality and dirty-data handling

### 7.1 Injection plan

All five categories are enabled by default, each with a configurable 1.0% rate. Rates use category-specific denominators and deterministic selection:

| Category | Denominator | Default rate | Required handling |
|---|---|---:|---|
| Missing/null values | Eligible required measurement fields | 1.0% | Retain message if metadata is valid; exclude missing field, record a gap |
| Duplicate messages | Eligible logical telemetry messages | 1.0% | Retransmit original ID/payload; detect and count once |
| Physically invalid values | Eligible numeric measurement fields | 1.0% | Quarantine only invalid field; retain other valid fields |
| Late/out-of-order | Eligible telemetry messages | 1.0% | Delay/reorder without changing event timestamp; apply watermark policy |
| Inconsistent formats/units/timestamps | Eligible supported fields/events | 1.0% | Normalize explicit supported forms; quarantine ambiguous/unsupported forms |

Each category can be set to 0% to disable it. Report configured rate, actual eligible denominator, injected count/rate, detected count/rate, handled count, and outcomes separately. Do not mutate canonical source measurements when injecting a defect.

### 7.2 Handling and accounting

- Preserve the original raw payload unchanged in MongoDB. Store normalized values, validation results, quarantine metadata, and ingestion details separately.
- If required message metadata or `message_id` is absent/malformed, quarantine the full message.
- For a metadata-valid message, validate each measurement independently. A missing or physically invalid field does not invalidate other valid fields in that message.
- Do not silently substitute zero, interpolate, or infer missing values.
- Apply hard-bound validation after explicit unit/format normalization.
- Retain values outside normal operating ranges but within hard bounds as `OUT_OF_NORMAL_RANGE`; issue the configured warning/operational alert.
- Invalid values are excluded from calculations that depend on them and recorded with message/device/field/value/bounds/time/reason.
- Expose injected, detected, retained, field-excluded/quarantined, message-quarantined, normalized, accepted-late, beyond-watermark, reconciled, and rejected counts.

### 7.3 Validation bounds

Hard validity and normal simulation ranges are distinct. Boundaries are configurable master data.

| Field | Hard validity | Normal simulation range |
|---|---|---|
| `moisture_pct` | 0–100% VWC | 15–45% VWC |
| `soil_temp_c` | −20–80 °C | 18–40 °C |
| `air_temp_c` | −50–60 °C | 20–38 °C |
| `humidity_pct` | 0–100% | 40–95% |
| `wind_ms` | 0–75 m/s | 0–10 m/s |
| `rain_mm` | 0 to dynamic maximum | 0 to the dynamic maximum |
| `solar_wm2` | 0–1500 W/m² | 0–1100 W/m² |
| `flow_lpm` | 0 to configured valve capacity (100 L/min provisional default) | 0–20 L/min |

For rainfall, both the default normal maximum and hard maximum are derived from the configured intensity limit and interval duration:

```text
max_rain_mm = max_rainfall_intensity_mm_per_hour
              * interval_duration_seconds / 3600
```

The configurable default intensity limit is 300 mm/hour, which gives approximately 0.0833 mm for a 1-second interval. Values above the configured normal range but within a separately configured hard limit are retained as `OUT_OF_NORMAL_RANGE`; values above the hard limit are quarantined. With the current default, normal and hard maximums coincide. Negative humidity, wind, rainfall, solar radiation, and flow are invalid. Zero solar at night and zero flow with a closed valve are valid.

### 7.4 Supported inconsistent representations

The category default remains 1.0%; its exact injection distribution among supported variants is open unless configured.

- **Timestamp:** canonical ISO 8601 UTC; alternative Unix epoch milliseconds only when explicitly identified. Do not guess seconds versus milliseconds.
- **Temperature:** Fahrenheit only with explicit `temperature_unit: "F"`; normalize with `(F − 32) * 5 / 9`.
- **Soil moisture:** fractional VWC only with explicit `moisture_format: "fraction"`; normalize with `fraction * 100`. Never infer from numeric magnitude alone.
- **Numeric strings:** parse only unambiguous numeric strings. Reject malformed, locale-dependent, or embedded-unit strings.
- Preserve the raw representation. Validate normalized values. Quarantine ambiguous or unsupported forms.

### 7.5 Late and out-of-order data

- Configurable default allowed lateness: 120 seconds.
- Use simulation/event time and event-time window assignment.
- Accept and deduplicate late records within the watermark; update affected eligible windows/calculations.
- Route records beyond the watermark to `LATE_DATA_QUARANTINE`, preserving raw data, event and ingestion timestamps, and reasons. Exclude them from already-finalized real-time windows.
- A reconciliation process may validate/deduplicate quarantined records and issue versioned daily/warehouse corrections. Never silently overwrite finalized results.
- Apply the same rules to live processing and backfill; account separately for accepted-late, quarantined, reconciled, and rejected records.
- Exact watermark finalization and tie-breaking are specified in
  TICKET-004 and the event-time ADR. Watermark is maximum
  observed event time minus 120 seconds; the equality boundary is accepted
  only while the affected output remains open. Finalized outputs can change
  only through versioned reconciliation.

## 8. Event time, freshness, and local calendar

- Event timestamps are UTC; local calendar boundaries use `Asia/Jakarta`.
- Crop age and simulation freshness use the event-time simulation clock, including during replay/backfill.
- Store wall-clock processing time only as operational metadata.
- A valid, deduplicated weather or soil reading is fresh when its event-time age is ≤5 seconds; older readings are stale.
- Invalid, duplicate, quarantined, or late messages do not restore freshness.
- Apply soil freshness independently per sensor; apply weather freshness per station.
- When weather status is uncertain, block new recommendations for the station's three zones and immediately fail-safe close active valves assigned to it.
- Keep `RAIN_STATUS_UNCERTAIN`, active rain, and post-rain holdoff as separate states.

## 9. Streaming KPIs and alerts

### 9.1 Spark windows

Spark Structured Streaming uses two independent, non-overlapping event-time tumbling windows:

- 5 minutes
- 30 minutes

Use the 120-second allowed-lateness policy and deduplicate by `message_id` before aggregation. Store window start/end, zone/device/measurement dimensions, valid sample/interval counts, and coverage/DQ information. Missing intervals are not zeroes. Required KPIs include average soil moisture and soil temperature per zone and relevant weather/valve metrics.

Require at least 90% valid, deduplicated interval coverage independently for each device and measurement field. At the default 1-second cadence, this means at least 270 of 300 expected intervals in a 5-minute window and 1,620 of 1,800 in a 30-minute window. Missing, invalid, duplicate, quarantined, and otherwise ineligible intervals do not count as valid. Publish a device/measurement KPI only when it meets the threshold.

For zone-level soil moisture and temperature:

- If both assigned sensors meet the threshold, publish their arithmetic mean with normal confidence.
- If exactly one meets the threshold, publish that sensor's value with `REDUCED_CONFIDENCE` and identify the contributing sensor.
- If neither meets the threshold, do not publish the zone aggregate; mark `INSUFFICIENT_COVERAGE`.

Preserve expected count, valid count, coverage percentage, contributing devices, and confidence. Do not treat insufficient coverage as zero or fabricate values. Make the 90% threshold configurable and apply the same policy to both window sizes, live processing, replay, and backfill.

### 9.2 Soil operational alerts

Only fresh, valid, deduplicated observations may create or resolve operational alerts. Hard-invalid values produce DQ events, not agricultural alerts.

Strict alert conditions:

| Alert type | Condition |
|---|---|
| `SOIL_MOISTURE_LOW` | VWC < 15% |
| `SOIL_MOISTURE_HIGH` | VWC > 45% |
| `SOIL_TEMPERATURE_LOW` | Soil temperature < 18 °C |
| `SOIL_TEMPERATURE_HIGH` | Soil temperature > 40 °C |

Values equal to a normal boundary do not alert. Alert state is independent for each device and alert type. Create one event on a normal-to-abnormal crossing; keep it active during continued abnormal readings; auto-resolve only on a fresh valid return to normal. Invalid/missing/stale readings do not create or resolve alerts. Preserve creation, last-abnormal, resolution, device/zone, type, observed value, threshold, and status. Re-entry into abnormal state creates a new alert ID.

### 9.3 Rain state and holdoff

- `rain_mm` is an interval increment; threshold defaults to 0.0 mm.
- A valid, deduplicated interval with `rain_mm > rain_detection_threshold_mm` establishes active rain and updates the last rainy event timestamp.
- Suppress new recommendations during rain and for 30 minutes after the last valid rainy event.
- Evaluate holdoff and weather freshness using event time.
- Missing, invalid, duplicate, quarantined, or late messages cannot establish confirmed rain or confirmed dry status.
- If weather is uncertain, block recommendations and fail-safe close any active valve for that station's zones.
- Preserve state, affected zones, station ID, last valid telemetry, reason, and suppression/stop events.

## 10. ET₀, ETc, and daily weather aggregation

### 10.1 Inputs and site assumptions

For each station and `Asia/Jakarta` period, derive temperature, relative
humidity, 2 m wind, and solar-energy aggregates from valid, deduplicated
interval records. Integrate `solar_wm2` as
`solar_wm2 * interval_duration_seconds / 1,000,000` MJ/m². Convert wind
measured above 2 m with the FAO logarithmic wind profile:
`u2 = uz * 4.87 / ln(67.8*z - 5.42)`. The default sensor height is 2 m, so
the default conversion is identity.

Daily final ET₀ additionally derives `Tmax`, `Tmin`, `RHmax`, and `RHmin` from
the valid local-day observations. Hourly ET₀ uses the period's mean values.
Coverage is calculated independently for every raw interval variable used by
each method.

Use the FAO-56 saturation-vapour-pressure, slope, atmospheric-pressure,
psychrometric-constant, extraterrestrial-radiation, clear-sky-radiation, and
net-radiation equations. Their constants, equation numbers, source citations,
and worked vectors are specified in [`docs/et0-method.md`](docs/et0-method.md).
The approved site latitude/elevation and station-zone mapping are in §4. Do
not fill missing weather with zero. Preserve expected, valid, missing, invalid
intervals and per-input coverage.

### 10.2 Provisional hourly ET₀

- Compute FAO-56 Penman–Monteith hourly ET₀ (FAO-56 Eq. 53) for each completed
  `Asia/Jakarta` local hour. Use mean hourly temperature, RH, and 2 m wind;
  actual vapour pressure is `ea = e°(Tmean) * RHmean / 100`.
- Compute hourly net radiation as net shortwave minus net longwave radiation.
  Use the hourly extraterrestrial-radiation period, the FAO cloudiness
  correction, daylight soil heat flux `G = 0.1 Rn`, and nighttime
  `G = 0.5 Rn`. For nighttime cloudiness, reuse the observed `Rs/Rso` from
  2–3 hours before sunset; if no such valid observation exists, mark the
  hour `INVALID_REQUIRED_INPUTS` rather than guessing.
- Use the hourly aerodynamic coefficient `37 / (Tmean + 273)` in Eq. 53.
  Keep the signed intermediate result for audit; expose `max(0, calculated)`
  as irrigation-demand ET₀ so nighttime condensation cannot create negative
  crop demand.
- Expected one-second intervals/hour: 3,600; minimum valid intervals at the 90% default: 3,240.
- Require at least 90% coverage independently for each required input at each station/hour.
- If coverage or required inputs fail, mark the hour `INCOMPLETE_COVERAGE` or `INVALID_REQUIRED_INPUTS`; exclude its ET₀ from `provisional_et0_to_date`.
- Sum qualifying completed hourly ET₀ values from local midnight. Do not extrapolate a full-day total from partial daily statistics.
- Preserve hourly values, coverage, calculation timestamps, and the provisional accumulation history. Clearly label it provisional.

### 10.3 Official daily final ET₀

- Independently calculate `final_daily_et0` with FAO-56 daily Penman–Monteith
  (Eq. 6) using full local-day aggregates; do not copy the provisional
  accumulation. Compute `Tmean = (Tmax + Tmin)/2`,
  `es = (e°(Tmax) + e°(Tmin))/2`, and
  `ea = (e°(Tmin)*RHmax + e°(Tmax)*RHmin)/200`. Calculate daily net radiation
  from integrated solar energy and the FAO-56 daily radiation procedure; use
  `G = 0`.
- Use `900 / (Tmean + 273)` in the daily aerodynamic term. Keep the signed
  intermediate result for audit and expose no negative irrigation-demand ET₀.
- Expected one-second intervals/local day: 86,400; minimum at the 90% default: 77,760, independently for each station and required input.
- Publish an official daily result only if overall and required-variable coverage rules pass.
- Otherwise mark the station/day `INCOMPLETE_COVERAGE` or `INVALID_REQUIRED_INPUTS` and do not publish a finalized ET₀ value.
- Late-data reconciliation may publish a versioned correction with coverage, inputs, reason, execution time, and configuration version. Preserve previous results.
- Numerical reproduction tolerances are 0.01 mm/hour and 0.05 mm/day against
  the published FAO-56 worked results; calculation tests also compare
  full-precision local vectors at 1e-6 absolute tolerance. These tolerances
  account for published intermediate rounding, not field-model accuracy.

### 10.4 Crop ET

Calculate crop ET separately for both provisional and final values:

```text
ETc = Kc * ET0
```

Use the configured stage/Kc values in §4.3. Apply provisional ETc to live water-balance updates and final ETc to daily reconciliation. Preserve ET₀, Kc, ETc, crop day/stage, weather-station ID, coverage, calculation timestamp, and configuration version.

## 11. Soil-water state and correction

### 11.1 Configurable soil defaults

| Parameter | Default |
|---|---:|
| `target_vwc_pct` | 30.0% |
| `field_capacity_vwc_pct` | 35.0% |
| `wilting_point_vwc_pct` | 15.0% |
| `rainfall_infiltration_factor` | 0.80 |
| `alpha` | 0.30 |
| Initial VWC | 30.0% |
| Initial deficit/surplus/drainage | 0 mm each |

Validate `wilting_point_vwc_pct < target_vwc_pct < field_capacity_vwc_pct`. These are configurable, versioned simulation assumptions. All zones start at the target state at the configured simulation start.

### 11.2 Water-state rules

Use the event-time water balance, with ETc as crop demand:

```text
deficit = previous_deficit + ETc - effective_rainfall - actual_irrigation
```

Apply the approved state transitions:

- Target VWC is the zero-deficit reference.
- Below target is represented as non-negative deficit.
- Above target is represented as stored surplus, capped at field capacity.
- Effective rainfall and actual delivered irrigation reduce deficit first, then fill available surplus storage.
- ETc consumes stored surplus first, then increases deficit.
- Water above the storage limit is deep drainage.
- Deficit is capped at the configured wilting-point availability boundary. Maximum deficit is:

```text
max_deficit_mm =
  (target_vwc_pct - wilting_point_vwc_pct) / 100
  * effective_root_depth_m * 1000
```

- ET demand beyond available water is tracked separately as `unmet_et_demand_mm`.
- Maximum surplus storage is:

```text
max_surplus_storage_mm =
  (field_capacity_vwc_pct - target_vwc_pct) / 100
  * effective_root_depth_m * 1000
```

Keep model deficit, corrected deficit, surplus, ETc, raw/effective rainfall, runoff, actual irrigation, drainage, unmet ET demand, and timestamps/version metadata distinct. Never allow negative deficit or storage above capacity.

Effective rainfall:

```text
effective_rainfall_mm = valid_rainfall_mm * rainfall_infiltration_factor
runoff_mm = valid_rainfall_mm - effective_rainfall_mm
```

Actual delivered irrigation is measured in liters and converted to depth using the effective-dated block area:

```text
irrigation_depth_mm = delivered_volume_liters / block_area_m2
```

The default 10 m² block area, soil parameters, and infiltration factor are illustrative simulation assumptions.

### 11.3 Soil-observation correction

At each fixed five-minute event-time boundary:

1. Select fresh, valid, deduplicated readings from each of the zone's two soil sensors.
2. Use their arithmetic mean when both qualify; with one qualifying sensor, use it and mark reduced confidence; with none, skip correction and retain model state.
3. Preserve individual values, zone value, coverage/confidence, and correction timestamp.
4. Calculate sensor-derived deficit from target VWC and current effective root depth, constrained by the wilting-point maximum.
5. Apply:

```text
corrected_deficit_mm =
  (1 - alpha) * model_deficit_mm
  + alpha * sensor_derived_deficit_mm
```

`alpha = 0.30` by default and is constrained to [0, 1]. Keep model, observation-derived, and corrected values separate. Use corrected deficit for recommendations. Idempotency key includes zone and correction-window timestamp. Immediate soil alerts do not wait for this correction cadence.

### 11.4 Delivery-correction replay

When an eligible late delivery correction affects a zone, rebuild that zone's full history from the configured initial simulation state through the current simulation endpoint. Do not begin from a persisted runtime water-balance or recommendation-trigger state.

- Initialize model deficit and surplus from the configured initial state. Before the first soil-observation correction, initial corrected deficit equals initial model deficit.
- Recompute water balance and five-minute soil-observation corrections chronologically from the corrected delivery set, using event-time-effective configuration.
- Recompute recommendation trigger state chronologically under §12.1. Historical threshold transitions update versioned analytical eligibility state only; they do not emit retroactive recommendations, operator decisions, or actuations.
- Preserve previously emitted recommendations, operator decisions, physical actuation events, and audit records as immutable historical facts.
- Prepare a reconciliation bundle containing the corrected delivery version, all dependent water-balance and soil-corrected results through the current endpoint, the reconstructed trigger state, and any pending-recommendation revalidation result.
- Publish the corrected delivery, dependent results, and trigger state atomically as the current bundle. Until the bundle commits, the previous bundle remains current. A failed replay must not expose partial current results.

## 12. Irrigation recommendations, operator decisions, and actuation

### 12.1 Recommendation policy

- Default shared threshold: `irrigation_deficit_threshold_mm = 20.0`.
- Create an advisory when corrected deficit crosses from below to `>=` threshold.
- For a fresh simulation or full-history correction replay, initialize the trigger from the configured initial state: before any soil-observation correction, initial corrected deficit equals initial model deficit. Set the trigger to `ARMED` when that deficit is below the threshold and `DISARMED` when it is at or above the threshold. An initial value at or above threshold is not itself an upward crossing.
- During correction replay, ignore any previously persisted runtime trigger state. Rebuild armed/disarmed transitions chronologically from the corrected deficit history as specified in §11.4. Reconstructed historical crossings are analytical eligibility history only and do not create operational recommendation events.
- Preserve corrected deficit as the demand signal. Calculate the modeled available storage capacity as:

```text
modeled_available_storage_capacity_mm =
  max(0, model_deficit_mm + max_surplus_storage_mm - stored_surplus_mm)
```

- Cap the proposed irrigation depth to the lesser of the non-negative corrected deficit and modeled available storage capacity. If available capacity is zero or negative, do not create an actionable recommendation; record `NO_AVAILABLE_STORAGE_CAPACITY`.
- Convert the capped depth to volume with `proposed_irrigation_volume_liters = proposed_irrigation_depth_mm * block_area_m2`.
- Preserve the original corrected deficit, uncapped requested depth, modeled available capacity, capped depth, proposed volume, and block area for auditability. Do not alter the modeled state to force agreement with the corrected deficit.
- A recommendation is not delivered water and does not change valve state.
- Permit at most one active recommendation per zone. Do not repeat while it remains above threshold. Re-arm only after it drops below threshold; only a subsequent upward crossing can create another recommendation.
- Detect and record an upward crossing even when creation is blocked by active rain, post-rain holdoff, or uncertain weather. Keep at most one idempotent deferred trigger per zone with its timestamp, corrected deficit, threshold, and blocking reason; do not create an actionable recommendation, schedule a decision, or actuate while blocked.
- When the block clears, re-evaluate current weather, crop activity, and corrected deficit. Create exactly one recommendation if the crop is active and deficit remains `>=` threshold. Discard the deferred trigger if deficit is below threshold or the crop is completed. Deferred creation remains subject to the one-active-recommendation and re-arming rules.
- Persist lifecycle state and crossing evidence so retries/restarts cannot create duplicates.
- Preserve threshold/configuration version, corrected deficit, proposed depth/volume, block area, zone, trigger, timestamp, and explanation.

### 12.2 Operator scenario

- A deterministic scripted operator makes one terminal decision 60 simulated seconds after recommendation creation.
- Default approval/rejection rates: 70%/30%, keyed by a stable hash of recommendation ID and seed 42.
- No runtime randomness or processing order affects the decision.
- Rain above threshold or weather uncertainty before the decision cancels the pending recommendation; no decision or actuation follows. Preserve the canceled recommendation and reason. Cancellation is terminal.
- If an eligible reconciliation bundle commits while a recommendation is still pending and before its scheduled decision, revalidate it against that bundle's current corrected deficit, safety state, and modeled available storage capacity, using the effective configuration and block area.
- If the recommendation is no longer eligible or its original proposed dose exceeds the currently valid dose cap, cancel it terminally with reason `SUPERSEDED_BY_RECONCILIATION`. No operator decision or actuation follows.
- If it remains fully eligible and its original proposed dose remains valid, preserve the same recommendation ID and original 60-simulated-second decision deadline. Record the revalidation result; do not mutate or reschedule the recommendation.
- Reconciliation does not alter completed operator decisions or physical actuation events.
- A rejected recommendation never actuates. Only an approved recommendation can proceed.
- Dashboard controls are not required for the initial implementation.

### 12.3 Simulated actuation

- An approved recommendation opens its corresponding simulated valve. Flow telemetry follows the actual valve state.
- Keep target/proposed volume separate from measured actual delivery.
- Integrate only valid, deduplicated flow while `valve_open == true`; preserve final-interval overshoot.
- Close when accumulated valid delivered volume reaches or exceeds the approved target.
- Missing/invalid flow is never interpreted as delivery.
- If valid flow/valve telemetry is absent for more than five simulated seconds during actuation, issue a simulated close and mark `INTERRUPTED_UNCERTAIN`.
- Valid rain during actuation immediately closes the valve and marks `INTERRUPTED_RAIN`.
- Weather uncertainty during actuation immediately closes the valve and marks `INTERRUPTED_WEATHER_UNCERTAIN`.
- Preserve target, valid measured volume, remaining target, start/end/interruption times, triggering event, and reason.
- Interrupted actuation does not auto-resume. A new recommendation and approval are required.
- All events must be deterministic and idempotent; link recommendation, decision, actuation, valve, and delivery records.

## 13. Master-data versioning

Device mappings, crop calendar/Kc/root depth, soil parameters, thresholds, simulator settings, validation bounds, rain/flow settings, and relevant operator/actuation policy are configurable in `irrigation_master`.

Each configuration version has a stable version ID, effective start/end timestamps in `Asia/Jakarta`, parameter values, and creation/update metadata. Apply configuration by event-time effective period. Preserve the version ID on every derived calculation/fact.

Changes must not silently recompute prior ET, water balances, recommendations, alerts, or volumes. An explicitly requested recalculation creates a new auditable result/reconciliation version, preserving old results, reason, execution time, and configuration version.

## 14. Historical ETL and warehouse

### 14.1 Airflow/Pandas schedule and execution

- Run incremental ETL every 15 minutes by default; make schedule configurable and use `Asia/Jakarta`.
- Run daily reconciliation after the local calendar day closes and daily weather/ET₀ finalization is complete.
- Extract raw telemetry from MongoDB and applicable effective-dated data from `irrigation_master`.
- Reapply/verify normalization, deduplication, validation, DQ, event-time, and late-data rules.
- Use bounded Pandas chunks (10,000-record default); never load the full seven-day dataset into one DataFrame.
- Use deterministic indexed pagination, preferably by `(event_timestamp, message_id)`, and persistent checkpoints so jobs resume safely.
- Use idempotent upserts, stable keys, source message identities, watermarks, and versioned corrections. Chunk boundaries must not change results.
- Support repeatable seven-day backfills and incremental/daily reconciliation.

### 14.2 Star-schema grains

At minimum, use conformed `dim_zone`, `dim_device`, `dim_crop`, and `dim_time` dimensions and these facts:

| Fact | Grain and content |
|---|---|
| `fact_zone_hourly` | One row per zone per Asia/Jakarta calendar hour; hourly soil/weather/ET₀/ETc/water-state/irrigation/DQ coverage metrics where valid |
| `fact_irrigation_event` | One row per distinct lifecycle event, with event type; recommendation, approval/rejection/cancellation, actuation, completion/interruption |
| `fact_alert_event` | One row per distinct operational alert lifecycle event with type, device/zone, value, threshold, times, status |

Status changes must not inflate distinct recommendation counts. Keep agricultural operational alerts separate from DQ events. Include appropriate keys, constraints, and indexes. Facts must retain source/configuration/reconciliation provenance. No missing interval is silently treated as zero.

Historical and current views must retain reconciliation bundle and result-version lineage. A current view must not combine a corrected delivery version with dependent balance or trigger state from a different, uncommitted bundle; retain superseded results for audit.

Warehouse questions must include:

- Which zones have the most frequent abnormal soil conditions?
- How many recommendations were created per day and zone?
- How much water was actually delivered per zone per day?
- How do proposed and actual irrigation compare?
- What data-quality defects were injected, detected, and handled?

## 15. Grafana requirements

Provision version-controlled dashboards and data sources. Show:

- Real-time zone soil moisture and temperature.
- Weather conditions and freshness/rain state for each station/zone group.
- Valve state, flow, actual delivered volume, and actuation interruptions.
- Corrected deficit, stored surplus, unmet ET, recommendations, decisions, and proposed-versus-actual water.
- 5- and 30-minute KPIs and operational alerts.
- Historical daily ET₀/ETc, rainfall, corrected water balance, recommendations, and actual irrigation.
- Comparisons across all six zones.
- DQ summaries, coverage, active alert state, and injected/detected/handled counts.

Clearly distinguish provisional ET₀ from finalized daily ET₀; `RAIN_STATUS_UNCERTAIN` from active rain/holdoff; recommendations from actual delivery; and operational alerts from DQ warnings.

## 16. Deployment, configuration, and constraints

The complete stack must be local and reproducible with:

```bash
docker compose up --build
```

The implementation stack is pinned in
[`docs/architecture-decisions.md`](docs/architecture-decisions.md): Eclipse
Mosquitto 2.0.23; Apache Kafka 3.8.1 in single-node KRaft mode; Spark 3.5.3
with its matching Structured Streaming Kafka connector; MongoDB 7.0.16;
MySQL 8.4.4; Apache Airflow 2.10.4; and Grafana 11.4.0. The Python bridge
uses Paho MQTT 2.1.0 and confluent-kafka 2.8.0. This is a local coursework
profile, not a production high-availability deployment. Exact tags may only
be updated with a compatibility test and a SPEC change.

Provide Docker Compose configuration, health checks where appropriate, persistent service configuration, reproducible database initialization/provisioning, README setup instructions, and `.env.example`. Do not commit credentials, private passwords, database volumes, or virtual environments. No paid cloud services or physical hardware.

Keep secrets out of source control. All simulation defaults and service settings must be configurable without silently changing the approved defaults. The selected project root is the dedicated `PID-D-09-TugasAkhir/PID-D-09` directory; other PID folders are read-only references.

## 17. Acceptance criteria and testing requirements

The project is not complete until implementation tickets trace to these criteria and the relevant tests pass.

### 17.1 Assignment-scale and reproducibility

- Exactly 20 logical devices are configured: 12 soil sensors, 2 weather stations, 6 valves.
- Default simulator cadence and interval semantics yield 12,096,000 logical messages for the exact seven-day period, before duplicate retransmissions.
- Re-running with the same configuration/seed reproduces logical records, message IDs, dirty-data selections, and event-time results.
- Repeating Mongo imports, Spark processing, Airflow chunks, and backfills does not duplicate logical records or facts.

### 17.2 Pipeline and data quality

- Live telemetry traverses MQTT QoS 1, bridge, Kafka, Spark, Mongo raw storage, and MySQL real-time output.
- Bulk backfill places both the seven-day raw telemetry and applicable metadata in MongoDB without bypassing DQ accounting.
- Each of the five dirty-data categories is independently configurable, injects deterministically at the specified 1.0% default/denominator, and has separately measurable injected, detected, and handled outcomes.
- At the default 1-second cadence, the 300 mm/hour rainfall limit yields a normal/hard maximum of approximately 0.0833 mm per interval; boundary classification is consistent in live and backfill paths.
- Duplicate rainfall/flow never inflates aggregates or water volume.
- Missing/invalid fields are not silently zero-filled; valid fields in a partial message remain processable.
- Within-watermark late events update eligible outputs; beyond-watermark records are quarantined and auditable.
- Supported alternate formats normalize correctly; ambiguous/unsupported formats are quarantined.
- Hard and normal bounds, field-level quarantine, alert/DQ separation, and source-payload immutability are tested.

### 17.3 Streaming, freshness, alerts

- 5- and 30-minute tumbling windows use event time and the 120-second late-data policy.
- Each device/measurement KPI requires 90% coverage: at least 270/300 valid intervals for 5 minutes and 1,620/1,800 for 30 minutes. Zone soil aggregation follows the both/one/neither sensor confidence policy; missing intervals are not interpreted as zero.
- Weather and soil freshness decisions use the event-time simulation clock and five-second defaults.
- Soil alerts use strict boundaries, edge-triggering, automatic resolution, and idempotent state transitions.
- Rain holdoff, uncertain weather suppression, and affected-zone mapping are tested.

### 17.4 ET, water balance, and recommendations

- Hourly provisional and independent daily final ET₀ use the approved FAO-56 method; hourly/daily coverage statuses and 90% thresholds behave as specified.
- Kc/root-depth stage transitions use simulated crop age and configured version.
- Water-balance tests cover deficit, surplus, infiltration/runoff, drainage, actual irrigation conversion, wilting-point cap, unmet ET, and correction.
- Sensor correction runs once per 5-minute boundary, handles two/one/no fresh sensors, and is idempotent.
- Recommendations trigger at `>=20 mm` on an upward crossing, respect storage capacity/rain/freshness, and do not repeat until re-armed.
- Crossings during rain/holdoff/weather uncertainty are deferred and reevaluated when safe; completed crops and below-threshold deficits discard deferred triggers.
- A proposed dose is capped by modeled available storage capacity; zero capacity records `NO_AVAILABLE_STORAGE_CAPACITY` and cannot produce an actionable recommendation.
- Crop recommendations stop from Day 120; telemetry and monitoring continue, and replanting requires explicit configuration.
- Operator decisions are deterministic at the 70/30 default and occur after 60 simulated seconds. Pending cancellation and all actuation stop/timeout conditions are tested.
- Proposed volume is not confused with actual measured volume; final-interval overshoot is preserved.

### 17.5 ETL, warehouse, and deployment

- Airflow runs the 15-minute incremental process and local-day reconciliation; chunked 10,000-record processing is bounded-memory, resumable, and idempotent.
- A chunked run matches the results of a small equivalent one-batch reference dataset.
- Effective-dated configuration and explicit recalculation produce versioned results without overwriting prior facts.
- Warehouse grains, foreign keys, indexes, and required analytical queries are verified.
- Grafana panels use the correct real-time versus historical databases and distinguish provisional/final and recommendation/actual states.
- `docker compose up --build` starts the local system; health checks and database initialization are verified.
- Tests cover unit behavior, component integration, end-to-end live flow, backfill/reconciliation, and required assignment compliance.

### 17.6 Assignment compliance checklist

- [ ] Custom Python simulator is the source of all generated data.
- [ ] MQTT, MQTT-to-Kafka bridge, Kafka, Spark Structured Streaming, event-time windows, and real-time alerts are implemented.
- [ ] MongoDB stores raw live and historical messages.
- [ ] MySQL stores master/reference data and the isolated star-schema warehouse.
- [ ] Pandas batch ETL and data-quality handling are orchestrated by Airflow.
- [ ] At least 20 devices and seven days of reproducible history are demonstrated.
- [ ] At least three dirty-data categories are injected; this project selects all five.
- [ ] Injected, detected, and handled counts are reported.
- [ ] Water-balance-based recommendations, rain delay, traceable events, and queryable historical results are demonstrated.
- [ ] Grafana shows required real-time, weather, valve, recommendation, deficit, historical, DQ, and alert views.
- [ ] Local Docker Compose, health checks, persistent configuration, `.env.example`, and setup instructions are provided.
- [ ] Final report, architecture and star-schema diagrams, findings, AI disclosure, and three-member contribution evidence are prepared in their later approved phases.

### 17.7 Final report and presentation evidence

The eventual repository structure includes the project README, `AGENTS.md`, this specification, Docker Compose and `.env.example`, documentation, source, SQL, tickets (after approval), `laporan.md`, `slides.pdf`, a demo video or video link, and three individual reflection files under `refleksi/`. These are later-phase deliverables and are not created in this SPEC phase.

The later approved report/presentation phase must include:

- Architecture and message-schema diagrams.
- Star-schema design.
- Data-quality summary, including configured/injected/detected/handled counts and rates.
- Signature irrigation challenge results and traceable historical outcomes.
- At least three data-driven findings.
- AI-usage disclosure.
- Individual contribution evidence and reflection for all three team members.
- A presentation deck and demo video or an accessible video link.

The eventual report/presentation files are not created in this SPEC phase.

## 18. Resolved implementation decisions and external inputs

The project owner authorized this implementation pass on 2026-12-05 to choose
and document the technical decisions below without waiting for another member
review. This authorization resolves implementation choices; it does not
represent lecturer approval, team consensus, or new grading requirements.

1. **Telemetry schema and identity — resolved.** Use the canonical JSON
   envelope, stable IDs, `zone_ids` array, representation metadata, and UUIDv5
   identity specified in [`docs/message-schema.md`](docs/message-schema.md).
   One shared weather event is stored once and mapped to its three zones.
2. **Local stack — resolved.** Use the pinned services, versions, bridge,
   Kafka KRaft mode, partition count, retention, and resource assumptions in
   [`docs/architecture-decisions.md`](docs/architecture-decisions.md).
3. **FAO-56 calculation contract — resolved.** Use the hourly Eq. 53 and
   independent daily Eq. 6 input transformations and calculations in §10 and
   [`docs/et0-method.md`](docs/et0-method.md). Published worked examples and
   explicit numeric tolerances are included there.
4. **Event time and reconciliation — resolved.** Use the ordering,
   watermark boundary, finalization, and full-history correction policy in
   TICKET-004 and [`docs/adr/0004-event-time-finalization.md`](docs/adr/0004-event-time-finalization.md),
   including approved DR-11 and DR-14 behavior. It remains implementation
   guidance, not evidence that a service has already passed its tests.
5. **Lecturer materials — partial external input, not a design decision.**
   `RUBRIK.md` and `TOPIK-3.md` were supplied and reviewed. The W1/W3/W5 item
   checklist referenced by the rubric is not present in the supplied README or
   files. No checklist items or score interpretations are inferred; the
   milestone-specific scoring evidence remains unavailable.
6. **Team allocation — partial external input, not a design decision.**
   Names and capability areas are recorded where provided. Student identifiers
   and individual availability/confirmation were not supplied and remain
   unknown. Do not invent them or change existing ticket ownership.
7. **Sensor depth and realistic simulation — resolved as assumptions.**
   Apply the balanced sensor-depth mapping in §4.1 and the deterministic
   day/night and soil-water dynamics in §6.2. These are explicit synthetic
   assumptions, not official agronomic guidance or observed local weather.

## 19. Configurable simulation assumptions

The following are defaults for this reproducible demonstration, not universal physical, agronomic, or operational standards:

- Malang coordinates/elevation; crop planting date/calendar/Kc/root curve.
- Equal 10 m² block areas and initial 30% VWC.
- Target/field-capacity/wilting-point VWC and 0.80 rainfall infiltration.
- 20 mm recommendation threshold, 30-minute rain holdoff, zero rain-detection threshold.
- 5-second soil/weather/valve telemetry freshness or timeout defaults.
- 300 mm/hour rainfall intensity limit with interval-derived normal/hard maximum (approximately 0.0833 mm per default 1-second interval).
- 10 L/min nominal valve flow, ±10% deterministic normal variation, 100 L/min provisional hard capacity.
- Balanced 10/30/60 cm soil-sensor depth mapping and deterministic day/night
  weather/soil response profile in §§4.1 and 6.2.
- 1.0% dirty-data injection defaults, 120-second allowed lateness, 90% ET₀ coverage thresholds.
- Seven-day date range, seed 42, 15-minute ETL cadence, 10,000-record chunk size, and 30-day Mongo raw retention.

These parameters are configurable and effective-dated/versioned where they affect derived results. Prior results are not silently recalculated when a parameter changes.

## 20. Risks and constraints

1. **Local resource use:** Kafka, Spark, Airflow, MongoDB, MySQL, and Grafana together are substantial for a lecturer's computer. The backfill has about 12.1 million logical records. Bulk ingestion and bounded Pandas chunks reduce risk but do not replace validation on the target machine.
2. **ET correctness:** Hourly provisional and daily final FAO-56 calculations have different inputs and must remain distinct. Formula details require authoritative verification before implementation.
3. **Event-time complexity:** Watermarks, simulated freshness, late-data revisions, rainfall holdoff, and stateful water balance must remain deterministic across live, replay, and backfill.
4. **Operational-state correctness:** Recommendations, operator decisions, actual measured irrigation, weather fail-safe stops, and flow timeouts are separate traceable events; conflating them would overstate delivered water.
5. **Simulation realism:** Crop, soil, weather, flow, and land values are simplified defaults. Results must not be presented as real farm measurements or operational agronomic advice.
6. **Scope and team contribution:** The project is broad; P0 assignment compliance and reproducibility take precedence over optional features. Future tickets must make three members' contributions visible without assigning work until names/capabilities are known.

## 21. Change control

The project owner authorized implementation on 2026-12-05, including the
resolved choices in §18. Changes to these choices must update this document
and preserve configuration/version and historical-result traceability.
Unavailable external inputs remain explicitly unknown; implementation must not
fabricate them or claim related acceptance evidence.
