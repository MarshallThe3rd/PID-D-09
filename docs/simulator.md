# Simulator

The simulator's approved default coverage interval is
`[2026-11-27T00:00:00+07:00, 2026-12-04T00:00:00+07:00)` in
`Asia/Jakarta`, at one logical event per second for each of 20 devices:
12 soil sensors, two weather stations, and six valves. The expected count
before retransmissions is 12,096,000 logical event slots. The configured
default seed is 42, and the block-area default is 10.0 m².

Each event timestamp marks the end of its measurement interval. For the
configured coverage `[start, end)`, the timeline utility yields deterministic
`(device_id, event_time)` slots in UTC at cadence-aligned interval ends in
`(start, end]`. Thus the default first timestamp is
`2026-11-27T00:00:01+07:00` and the last is
`2026-12-04T00:00:00+07:00`; all 604,800 one-second intervals are represented
per device. Counts are computed without materializing the full interval.
The CLI counts slots for the approved 20-device topology without constructing
device IDs. Its seed option only reports the configured seed; it does not
generate random values. No telemetry payloads or IDs are generated. The
utility does not define a message schema, device-ID convention, or
deterministic identity algorithm.

Run the timeline/count CLI from the project root:

```bash
python3 -m src.simulator
python3 -m src.simulator \
  --start 2026-11-27T00:00:00+07:00 \
  --end 2026-11-27T01:00:00+07:00 \
  --cadence 1 \
  --seed 42
```

`--start` is the inclusive coverage start and `--end` is the exclusive
coverage end; both require an ISO 8601 timezone offset. `--cadence` is a
positive whole number of seconds. Event timestamps mark interval ends, begin
one cadence after the coverage start, and include the coverage end when it
falls on the cadence grid. A trailing partial cadence is not counted. The
output reports the normalized UTC coverage boundaries, seed, device count,
and logical slot count. It is a timeline/count utility, not a
telemetry-generation command.

The local PRNG factory returns a new `random.Random` instance for an integer
seed. Simulator components can receive that instance explicitly; no
module-global random state is changed.

`sample_measurements` is a temporary, schema-neutral sampler for soil sensors,
weather stations, and irrigation valves. It samples independently within the
normal ranges in SPEC; rainfall is bounded by the supplied interval duration
and configured intensity, and open-valve flow uses the configured nominal
flow and variation (defaulting to the SPEC example of 10 L/min +/-10%). It
returns measurement values only, not timestamps, device IDs, message IDs, or
serialized telemetry.

This range-only sampler has no temporal correlations: measurements are not
weather- or crop-cycle-shaped, and open-valve flow is not keyed to a stable
interval identity. Seeded values therefore repeat only for the same PRNG seed
and call order; this is not reproducibility of complete telemetry records.
The defaults are temporary sampling defaults, not a replacement for
effective-dated T009 configuration. Schema and identity integration still
depends on T001, with T009 required for persisted configuration. These
limitations mean the sampler does not complete the full simulator acceptance
criteria.

Run the simulator tests from the project root:

```bash
python3 -m unittest discover -s tests/simulator -v
```

Canonical telemetry serialization, deterministic message IDs, and
effective-dated configuration remain pending their approved dependencies.
The CLI does not claim to implement those behaviors.
