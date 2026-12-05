# Separate hourly and daily FAO-56 ET₀

We calculate provisional hourly and finalized daily reference ET₀ independently
using FAO-56 Penman–Monteith, rather than deriving the daily result by summing
provisional hours. Each path uses its own period-specific radiation,
temperature, and humidity transformations; this preserves the FAO method's
time-step semantics and makes incomplete input explicit.
