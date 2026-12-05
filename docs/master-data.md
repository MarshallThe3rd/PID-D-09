# Master-data validation/access layer

`src/master_data` is a pure-Python, in-memory layer. It validates the approved
six-zone topology, exposes defaults stated in SPEC §§4.1–4.3, the rainfall
limit in §7.3, §§9.2–9.3, 11.1, and 12.1, and resolves caller-supplied
effective versions. It does not persist data, select a database/Compose stack,
define a wire or SQL schema, or assign production identifiers.

Topology IDs are opaque non-empty strings. The topology validator checks IDs
for duplicates within the zone and device identity groups; it makes no claim
about their format. In-memory weather-station assignments use zone references
to validate the approved groups (zones 1–3 and zones 4–6); this is not a
decision about telemetry message representation.

Configuration values use unit-bearing field names. The defaults are source
traceable to the SPEC sections above. The effective version API requires
explicit, timezone-aware start/end timestamps from its caller; it does not
invent a validity date for the approved defaults. Timestamps are normalized to
`Asia/Jakarta` for comparison, and lookups accept any aware event-time zone.
Ranges use `[effective_start, effective_end)`: the start is included, the end
is excluded, equal adjacent boundaries select the later version, and
overlapping ranges for one target are rejected. An omitted end is open-ended.

This half-open boundary rule is the access layer's explicit local behavior; it
does not settle unrelated event-time ordering decisions. SQL/DB persistence
remains out of scope until TICKET-008 and the approved stack are ready.
