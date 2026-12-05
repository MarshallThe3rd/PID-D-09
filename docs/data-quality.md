# Field-level physical validation

`src.data_quality.validate_fields` validates caller-supplied measurement values
against caller-supplied hard and normal bounds. Policies are required; this
module does not load or invent device configuration. `rainfall_field_policy`
derives inclusive per-interval rainfall maxima from the explicitly supplied
intensity limits and interval duration.

Hard-bound failures, unsupported representations, and invalid numeric values
are excluded as individual fields. Valid fields in the same input mapping are
preserved. Values outside normal but within hard bounds are retained with an
`OUT_OF_NORMAL_RANGE` warning. Absent fields are reported only when the caller
lists them in `required_fields`; present null values are reported and omitted.
No missing values are defaulted. Fahrenheit temperatures and fractional soil
moisture are normalized only when the caller supplies the corresponding
explicit representation marker. Numeric strings must use an unambiguous
decimal/exponent form.

`normalize_timestamp(value, format=...)` converts timezone-aware ISO 8601
strings and explicitly tagged integer Unix epoch milliseconds to UTC-aware
`datetime` values. It rejects naive timestamps and does not infer timestamp
units; callers retain the original value separately for raw-payload provenance.

Validation issue codes are `MISSING_VALUE`, `INVALID_NUMERIC`,
`UNSUPPORTED_REPRESENTATION`, `OUT_OF_HARD_RANGE`, and
`OUT_OF_NORMAL_RANGE` (warning; value retained).

This is deliberately limited to field-level physical validation. TICKET-001
message identity/schema integration and TICKET-009 configuration integration
remain pending. Dirty-data injection and its denominators, raw persistence,
whole-message quarantine, and late-delivery/watermark handling are also pending;
this module does not implement those behaviors or define a wire format.
