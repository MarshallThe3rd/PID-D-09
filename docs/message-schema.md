# Canonical telemetry contract

**Status:** implementation decision, authorized 2026-12-05; schema version 1.0.

The simulator, MQTT bridge, Kafka topic, Mongo raw collection, streaming
consumer, and historical loader use one logical envelope. A weather station
produces one event with all its assigned zones; downstream consumers fan that
single event out to the zones. The event is immutable after publication.

## Envelope

```json
{
  "schema_version": "1.0",
  "message_id": "e1f09676-fc7b-5247-90bf-ae2ca50251ba",
  "device_id": "soil-01",
  "device_type": "soil_sensor",
  "zone_ids": ["zone-01"],
  "timestamp": "2026-11-27T00:00:01Z",
  "interval_duration_seconds": 1.0,
  "data": {
    "moisture_pct": 30.0,
    "soil_temp_c": 24.0
  },
  "representation": {}
}
```

`timestamp` is UTC RFC 3339 with `Z`; the event represents
`(timestamp - interval_duration_seconds, timestamp]`. `zone_ids` is sorted,
non-empty, and checked against effective-dated master data. Only the canonical
measurement keys and units in SPEC §5.3 are emitted.

| `device_type` | Device IDs | `zone_ids` |
|---|---|---|
| `soil_sensor` | `soil-01`–`soil-12` | One assigned zone |
| `weather_station` | `weather-01`, `weather-02` | Three assigned zones |
| `irrigation_valve` | `valve-01`–`valve-06` | One assigned zone |

Zones are `zone-01`–`zone-06`. `weather-01` maps to zones 01–03 and
`weather-02` to zones 04–06. Device-to-zone IDs are stable and are not derived
from display labels.

| Zone | Soil sensor / depth | Soil sensor / depth | Valve |
|---|---|---|---|
| `zone-01` | `soil-01` / 10 cm | `soil-02` / 30 cm | `valve-01` |
| `zone-02` | `soil-03` / 10 cm | `soil-04` / 60 cm | `valve-02` |
| `zone-03` | `soil-05` / 10 cm | `soil-06` / 30 cm | `valve-03` |
| `zone-04` | `soil-07` / 10 cm | `soil-08` / 60 cm | `valve-04` |
| `zone-05` | `soil-09` / 30 cm | `soil-10` / 60 cm | `valve-05` |
| `zone-06` | `soil-11` / 30 cm | `soil-12` / 60 cm | `valve-06` |

## Device payloads

Soil:

```json
{"moisture_pct": 30.0, "soil_temp_c": 24.0}
```

Weather:

```json
{
  "air_temp_c": 28.0,
  "humidity_pct": 76.0,
  "wind_ms": 1.8,
  "rain_mm": 0.0,
  "solar_wm2": 425.0
}
```

Valve:

```json
{"valve_open": false, "flow_lpm": 0.0}
```

`rain_mm` is the interval increment. `flow_lpm` is the interval-average
reading. A closed valve normally reports zero flow. These values are
measurements, not a recommendation or a command.

## Representation metadata

Canonical events use an empty object. Supported alternate forms are indicated
explicitly and retain the original value:

```json
{"timestamp_format": "unix_epoch_ms"}
{"temperature_unit": "F"}
{"moisture_format": "fraction"}
```

Only the field to which an indicator applies may use that alternate form.
Unknown, contradictory, or missing indicators for an alternate representation
are rejected or quarantined according to SPEC §7.4; units are never inferred
from magnitude.

For `unix_epoch_ms`, `timestamp` is an integer; for canonical ISO 8601 and
explicit-offset ISO 8601 values, it is a string. `temperature_unit: "F"`
applies to the temperature measurement field(s) in that device's `data`.
`moisture_format: "fraction"` applies only to `moisture_pct`.

## Identity

`message_id` is UUIDv5 in namespace
`bbbe07f2-7fbe-54a9-a49e-583eac323749`. The UTF-8 name is the following
pipe-delimited tuple. Each component is converted to its canonical string
representation shown below; pipe characters in string components are escaped
as `\u007c` before joining:

```text
pid-d09-message-v1|open-field-v1|42|soil-01|2026-11-26T17:00:01.000000Z|1
```

The default generation profile is `open-field-v1`; seed defaults to `42`.
Timestamp is normalized to UTC and formatted with six fractional digits.
Interval seconds use a canonical decimal string with no exponent and no
trailing zeroes. Device identity, seed, profile, timestamp, and interval are
part of logical identity. Payload values, ingestion time, processing time,
transport retry count, and run ID are not. Changing generated source values
requires a new generation profile ID.

An identical retry/backfill retains the ID. A duplicate-injection event is a
second transport delivery of the exact same logical envelope and ID. A
same-ID/different-canonical-payload collision is an identity conflict: retain
the first raw event, record the conflicting payload separately, and do not
silently overwrite it.

## Operational timestamps and raw preservation

The canonical simulator envelope contains event time only. Ingestion time and
processing time are attached as separate operational metadata by the receiving
service; they are not added by mutating the source payload. Mongo stores the
original received bytes plus parsed canonical fields and metadata sidecars.
This keeps retries and historical backfills deterministic while retaining
transport provenance.

The message payload is UTF-8 JSON with no insignificant whitespace when
serialized canonically. Object keys are serialized in lexical order for
byte-for-byte reproducibility. Source serialization and decoded field values
are both retained in raw storage.

## Validation and schema examples

The application validator enforces the discriminated `device_type` payload,
stable ID pattern, UUID format, UTC timestamp, positive interval, non-empty
sorted `zone_ids`, and no unexpected measurement fields. JSON Schema is not
used as the sole runtime validation layer because zone relationships and
effective-dated assignments require master-data lookup.
