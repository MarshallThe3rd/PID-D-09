# Canonical telemetry identity

We use one versioned JSON envelope, stable device IDs, and a `zone_ids` array;
shared weather observations remain one event mapped to three zones. A UUIDv5
over generation profile, seed, device, normalized event time, and interval
duration keeps retries and backfills idempotent without including mutable
ingestion/processing timestamps or payload serialization. The schema and
identity are deliberately versioned because changing them affects every
downstream store and replay.
