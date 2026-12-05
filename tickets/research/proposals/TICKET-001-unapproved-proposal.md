# TICKET-001 — Telemetry schema and identity proposal

> **UNAPPROVED PROPOSAL — decision remains OPEN.** This evidence does not amend
> `SPEC.md`, close TICKET-001, or authorize implementation. All field layouts,
> identifiers, and identity inputs below require team approval.

## Scope and baseline

TICKET-001 covers the common telemetry envelope, the three device payloads,
stable device IDs, the shared-weather zone representation, alternate-format
indicators, and deterministic `message_id` semantics. The approved baseline is
`SPEC.md` §§4.1, 5.1–5.3, 6.1–6.2, and 7.4. In particular:

- Every logical message has a stable ID, device identity/type, event timestamp,
  device-specific data, ingestion time, and interval duration.
- Event timestamps are UTC; at 1 Hz, timestamp `t` represents `(t-1s, t]`.
- Canonical measurement names and units remain those in SPEC §5.3.
- Supported alternate timestamp, temperature, and moisture representations
  need explicit indicators and must not replace the original raw payload.
- One weather station serves three zones. A single scalar `zone_id` cannot
  express that assignment without losing or misrepresenting information.

## Proposed shape (illustrative only)

Use one common envelope with typed `data`; do not fan one weather observation
out into three raw messages. A candidate shape is:

```json
{
  "schema_version": "1",
  "message_id": "<deterministic-id>",
  "device_id": "<stable-device-id>",
  "device_type": "soil_sensor",
  "zone_ids": ["zone-01"],
  "timestamp": "2026-11-27T00:00:01Z",
  "interval_duration_seconds": 1.0,
  "data": {
    "moisture_pct": 30.0,
    "soil_temp_c": 24.0
  },
  "representation": {},
  "ingestion_timestamp": "2026-11-27T00:00:02Z"
}
```

Candidate `data` keys follow SPEC §5.3 exactly:

| `device_type` | Candidate `data` keys |
|---|---|
| `soil_sensor` | `moisture_pct`, `soil_temp_c` |
| `weather_station` | `air_temp_c`, `humidity_pct`, `wind_ms`, `rain_mm`, `solar_wm2` |
| `irrigation_valve` | `valve_open`, `flow_lpm` |

`processing_timestamp` should remain separate operational metadata and must
not become part of the simulator's logical source record or identity. Whether
the ingress-added `ingestion_timestamp` lives in this envelope or in separate
ingestion metadata needs approval; SPEC requires it to remain distinct from
event time.

The empty `representation` object above is illustrative. For alternate forms,
candidate explicit indicators correspond to existing SPEC §7.4 semantics:
`timestamp_format: "unix_epoch_ms"`, `temperature_unit: "F"`, and
`moisture_format: "fraction"`. The exact placement and names are not approved.
For example, preserve a Fahrenheit raw value and its indicator while deriving
canonical Celsius separately; never infer units from magnitude.

## Shared-weather zone representation alternatives

| Option | Wire representation | Benefits | Costs / risks |
|---|---|---|---|
| **A — universal `zone_ids` array (preferred proposal)** | Every message has a nonempty array. Soil/valve messages have one zone; a weather message has the station's three assigned zones. | Self-describing raw events; no scalar ambiguity; mapping at event time is inspectable; one raw event can feed three zones without triplicating raw records. | Repeats mapping in each message; requires validating the array against effective-dated master data; changes schema from the SPEC's open scalar wording. |
| **B — scalar only for single-zone devices, omitted for weather** | Soil/valve carry `zone_id`; weather carries only `device_id`, resolved through effective-dated master data at event time. | Smaller schema; assignment has one authoritative master-data source. | A historical weather event is not self-describing unless the correct mapping version is retained and resolved; missing or changed master data can alter replay results. |

Recommendation: consider Option A with a master-data consistency check and a
mapping/configuration version reference. Keep one weather event as one raw
event; fan it out only in derived per-zone processing. This is a proposal, not
an approved interpretation of `zone_id`.

## Device ID and identity proposals

Candidate stable IDs are opaque and independent of zone assignment, for
example `soil-01`–`soil-12`, `weather-01`–`weather-02`, and `valve-01`–`valve-06`.
These names are examples only; final casing, numbering, and mapping must be
approved and stored as master data.

For `message_id`, consider a versioned UUIDv5 identity over a canonical,
unambiguous tuple:

```text
identity_version
seed
telemetry_generation_profile_version
device_id
normalized_event_timestamp_utc
interval_duration_seconds
logical_sample_ordinal (only if needed to distinguish same-time samples)
```

The telemetry-generation profile version should cover settings that change
logical source telemetry, not analytic-only settings such as Kc or
recommendation thresholds. This avoids changing raw-event IDs merely because
downstream calculation configuration changes. Exclude ingestion time,
processing time, run IDs, and alternate raw formatting. An identical
logical-record retry or backfill with identical identity inputs should retain
the same ID. If the same ID arrives with a different normalized payload, flag
an identity conflict; do not overwrite the original raw event or silently
deduplicate away the conflict.

UUIDv5, tuple serialization, whether a sample ordinal is needed, and the
meaning/versioning of the telemetry-generation profile all remain open for
approval. The identity contract must guarantee uniqueness for distinct
logical records and stable IDs across retries, replay, and backfill.

## Required proposal review tests

Before TICKET-001 can be approved, the schema/identity examples should be
checked against at least these cases:

1. Soil, weather, and valve examples each use only their allowed canonical
   measurement keys and units.
2. One weather-station message identifies all three assigned zones, but is
   persisted once and only fanned out in derived processing.
3. Replaying a logical record with the same seed/profile/device/time/interval
   yields the same ID even when ingestion and processing timestamps differ.
4. Two supported raw representations that normalize to the same logical
   measurement follow the explicitly selected identity rule; unit indicators
   are mandatory and raw payloads remain distinguishable.
5. Same ID plus same normalized payload is an idempotent retry; same ID plus
   different normalized payload is a reported conflict, not an overwrite.
6. Different devices or distinct logical sample intervals produce distinct
   IDs; a telemetry-generation profile change follows the approved versioning
   rule.
7. Missing/ambiguous representation indicators and malformed IDs follow the
   SPEC quarantine rules.

## Approval questions

- Approve Option A, Option B, or another explicit shared-weather mapping?
- What exact envelope/key names and stable device IDs should be canonical?
- Which telemetry-generation settings belong in the identity version?
- Approve UUIDv5 and its canonical tuple, or select another deterministic
  identity algorithm?
- Is an ordinal needed for any supported same-device/same-time samples?
- Where do alternate-format indicators and ingress-added timestamps live?

## References

- [SPEC.md](../../../SPEC.md), §§4.1, 5.1–5.3, 6.1–6.2, 7.2, 7.4, and 18.
- [TICKET-001](../../TICKET-001.md).
- TICKET-001 evidence and examples in this proposal are limited to the approved
  SPEC semantics; no schema or identity choice is recorded as approved.
