# Simulator

The simulator's approved default timeline is the half-open local interval
`[2026-11-27T00:00:00+07:00, 2026-12-04T00:00:00+07:00)` in
`Asia/Jakarta`, at one logical event per second for each of 20 devices:
12 soil sensors, two weather stations, and six valves. The expected count
before retransmissions is 12,096,000 logical event slots. The configured
default seed is 42, and the block-area default is 10.0 m².

The timeline utility yields deterministic `(device_id, event_time)` slots in
UTC and counts them without materializing the full interval. The CLI counts
slots for the approved 20-device topology without constructing device IDs.
Its seed option only reports the configured seed; it does not generate random
values. No telemetry payloads or IDs are generated. The utility deliberately
does not define a message schema, device-ID convention, deterministic identity
algorithm, or which measurement interval a timestamp represents.

Run the timeline/count CLI from the project root:

```bash
python3 -m src.simulator
python3 -m src.simulator \
  --start 2026-11-27T00:00:00+07:00 \
  --end 2026-11-27T01:00:00+07:00 \
  --cadence 1 \
  --seed 42
```

`--start` is inclusive and `--end` is exclusive; both require an ISO 8601
timezone offset. `--cadence` is a positive whole number of seconds. The output
reports the normalized UTC boundaries, seed, device count, and logical slot
count. It is a timeline/count utility, not a telemetry-generation command.

The local PRNG factory returns a new `random.Random` instance for an integer
seed. Simulator components can receive that instance explicitly; no
module-global random state is changed.

Run the simulator tests from the project root:

```bash
python3 -m unittest discover -s tests/simulator -v
```

Canonical telemetry serialization, generated physical values, message IDs,
effective-dated configuration, and the event-end/boundary interpretation
remain pending their approved dependencies. The CLI does not claim to
implement those behaviors.
