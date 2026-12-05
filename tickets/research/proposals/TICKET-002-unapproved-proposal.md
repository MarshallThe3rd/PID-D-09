# TICKET-002 — Local stack and bridge proposal

> **UNAPPROVED PROPOSAL — DR-15 remains OPEN.** Versions, broker settings,
> resource estimates, and bridge choice below are candidates only. This note
> does not amend `SPEC.md`, close TICKET-002, authorize service installation,
> or authorize Compose/configuration work.

## Scope and evidence

TICKET-002 asks for compatible local versions, a bridge choice, Kafka mode,
partitions, retention, and resource assumptions. The approved architecture is
in `SPEC.md` §§3 and 16. The project is a 20-message/second demonstration; the
seven-day historical backfill is sourced from MongoDB, not Kafka.

The candidate matrix below summarizes the existing
[TICKET-002/003 source research](../TICKET-002-003-source-research.md). It is
not a fresh verification of current patch releases. Recheck official
documentation, image availability, CPU architecture, and exact pins immediately
before a later approval/implementation.

| Component | Candidate from existing research | Compatibility note / unresolved validation |
|---|---|---|
| Python | 3.12 | In the reported support overlap for Spark 4.3 and Airflow 3.4. Verify the selected client-library matrix. |
| Java | 21 | Reported supported by Spark 4.3 and Kafka 4.4. |
| MQTT broker | Eclipse Mosquitto 2.1.4 | Candidate patch from the cited release feed; recheck current maintained patch. |
| Kafka | Apache Kafka 4.4.0 | Candidate single-node KRaft baseline; not a high-availability deployment. |
| Spark | Apache Spark 4.3.0 with Scala 2.13 Kafka connector | Spark's connector artifact is version/Scala-specific. The existing research explicitly says the docs do not certify the exact Spark 4.3 ↔ Kafka 4.4 pair; require a compatibility smoke test before pinning. |
| MySQL | 8.4 LTS, latest selected patch | Reported compatible with Airflow 3.4 metadata support and Grafana's MySQL datasource. |
| MongoDB Community | Compare 8.0.x and 9.0.x | Select only after checking host CPU/OS and support runway; documented container requirement includes AVX on relevant versions. |
| Airflow | Apache Airflow 3.4.0 | Reported support for Python 3.11–3.14 and MySQL 8.4; Airflow's 4 GB guidance is not a full-stack capacity estimate. |
| Grafana | 13.1.x candidate | Existing research prefers this to avoid the MySQL datasource packaging/update change noted for 13.2; recheck current release behavior. |
| MQTT Python client | Eclipse Paho 2.1.0 candidate | Candidate for explicit MQTT QoS-1 acknowledgement control. |
| Kafka Python client | Confluent Kafka Python 2.16.x candidate | Candidate producer; exact Python/platform wheels and versions remain to be verified. |

Source links and more detailed compatibility notes are in the linked source
research; no exact stack has been selected.

## Bridge alternatives

| Option | Advantages | Risks / work |
|---|---|---|
| **Custom Python Paho-to-Kafka bridge (preferred proposal)** | Can explicitly use manual MQTT acknowledgement and acknowledge only after Kafka delivery confirmation; direct control of error reporting and `device_id` keying. | Adds a small maintained service; crash after Kafka accepts but before MQTT ack can redeliver and create duplicate Kafka records. Requires `message_id` dedupe and retry tests. |
| **MQTT/Kafka connector** | Less custom bridge code; configuration-driven deployment may be simpler. | Connector-specific QoS acknowledgement, retry, key mapping, and plugin/version compatibility must be established from its primary docs and tested. |

For either option, MQTT QoS 1 is at-least-once, not exactly-once. A downstream
acknowledgement cannot remove the crash window between Kafka delivery and MQTT
acknowledgement. Application idempotency remains keyed by the approved
`message_id`; never claim the bridge alone prevents duplicates.

## Broker, partitions, retention, and metadata candidates

- **Broker mode:** one combined KRaft broker/controller is the simplest
  development/demo candidate. It is not production HA. A multi-node
  controller/broker topology costs more local resources and is not justified by
  the specified message rate unless a grading requirement demands it.
- **Partitions:** one partition is the simplest candidate for the small demo
  and preserves a single Kafka log order. Keying records by `device_id` with
  multiple partitions can preserve per-device ordering while enabling
  parallelism, but adds ordering and local-resource considerations. Throughput
  at 20 messages/second does not itself require multiple partitions.
- **Retention:** because MongoDB supplies the seven-day backfill, Kafka
  retention is a live recovery/replay policy, not the historical archive.
  Existing research does not establish a required recovery window. A 24-hour
  log-append-time retention is one small-demo candidate, not an approved value;
  owners should select a recovery window and size it from measured payload
  volume before pinning.
- **Airflow metadata:** Airflow requires a metadata database. A separate
  `airflow_meta` logical database on the existing MySQL service is a candidate
  that avoids a new service, but it would add a fourth logical database to the
  three named in SPEC §3.3. This needs explicit approval/amendment or a
  different supported arrangement.
- **Resources:** existing source research cites Airflow's minimum guidance,
  not a measured total-stack footprint. A planning hypothesis of 16 GB as a
  tight floor and 24–32 GB as a more practical target is unmeasured and must
  not be represented as guaranteed. Validate startup and the seven-day
  backfill on a representative student/lecturer machine before declaring
  requirements.

## Proposed smoke-test gate (not run)

Before choosing exact Spark/Kafka pins, an authorized test should use the
selected exact images/artifact:

1. Start the intended local broker mode and create the proposed topic and
   partition count.
2. Publish keyed records and consume them with the exact Spark Kafka connector.
3. Verify key/value, offsets, timestamp handling, and event-time extraction.
4. Restart from checkpoint and prove that already-committed offsets are not
   double-applied.
5. Exercise broker unavailability and producer/consumer restart around
   acknowledgement boundaries; verify errors, replay, and `message_id`
   idempotency.
6. Record host architecture, memory, startup footprint, and backfill resource
   behavior.

No services or smoke tests were run for this proposal.

## Required approvals

The team must select or explicitly defer: service versions and pinning policy;
bridge; broker mode; topic partition count; Kafka recovery-retention window;
Airflow metadata arrangement; MongoDB major version after host compatibility
checks; and a measured resource baseline. The exact Spark/Kafka pairing remains
unverified until the smoke test is authorized and passes.

## References

- [TICKET-002](../../TICKET-002.md), [SPEC.md](../../../SPEC.md), §§3 and 16.
- [TICKET-002/003 source research](../TICKET-002-003-source-research.md), with
  its primary-source links for Spark, Kafka, Airflow, Mosquitto, Paho, MySQL,
  MongoDB, and Grafana.
