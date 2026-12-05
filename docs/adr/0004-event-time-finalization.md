# Deterministic event-time finalization

We order state changes by event timestamp and a stable precedence/entity key,
use a 120-second event-time watermark, and never mutate a finalized result
without a versioned reconciliation. This makes live and replay outcomes
independent of processing order; delivery corrections rebuild zone history and
publish dependent state atomically under DR-11/DR-14.
