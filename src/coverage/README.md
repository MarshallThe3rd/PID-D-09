# Standalone coverage kernel

This package is a pure, dependency-free evaluation kernel for the TICKET-014
coverage rules. It is **not integrated with Spark** and does not define event-time
ordering, window finalization, persistence, alert transitions, or wire schemas.

`evaluate_device_measurement` reports coverage for one device and measurement.
`aggregate_zone_soil` applies that evaluation independently to two assigned
sensors: it averages two qualifying values with normal confidence, returns one
qualifying value with reduced confidence, or withholds the zone value when
neither contributes. Missing values are never treated as zero.
