# Local stack and compatibility decisions

**Status:** implementation decision, authorized 2026-12-05.

The project uses the following pinned local stack. The single-node profile is
for a reproducible coursework demonstration, not production availability or
security.

| Component | Version | Decision |
|---|---|---|
| MQTT broker | Eclipse Mosquitto 2.0.23 | MQTT 3.1.1, QoS 1; local credentials are supplied through `.env`. |
| MQTT-to-Kafka bridge | Python 3.11, Paho MQTT 2.1.0, confluent-kafka 2.8.0 | Custom bridge preserves payload bytes, validates the device key, reports publish failures, and keys Kafka records by `device_id`. |
| Kafka | Apache Kafka 3.8.1 | One local KRaft broker/controller, plaintext only inside the Compose network, three partitions, replication factor 1, seven-day retention. |
| Streaming | Apache Spark 3.5.3, Scala 2.12, Java 17 | Structured Streaming Kafka connector version 3.5.3 for Scala 2.12. Checkpoint and sink outputs are idempotent by message/result identity. |
| Raw store | MongoDB 7.0.16 | Unique logical identity plus immutable raw payload and DQ/ingestion sidecars. |
| Relational store | MySQL 8.4.4 | One server with separately initialized `irrigation_master`, `irrigation_realtime`, and `irrigation_warehouse` databases. |
| Orchestration | Apache Airflow 2.10.4, Python 3.11 | LocalExecutor for the one-machine demonstration; Pandas 2.2.3; task retries use idempotent keys/checkpoints. |
| Dashboard | Grafana 11.4.0 | Provisioned data sources and dashboards; real-time and warehouse databases remain separate. |

The Kafka topic is `irrigation.telemetry`, keyed by `device_id`, with three
partitions. Three partitions permit limited consumer parallelism while all
events for one device retain partition ordering. A replication factor of one
and plaintext local traffic are accepted only because the broker is a single
developer/lecturer-local service. No cluster durability or network exposure is
claimed.

The Spark Kafka integration is version-matched to Spark (`spark-sql-kafka-0-10`
3.5.3, Scala 2.12); the Spark documentation describes the Structured Streaming
Kafka connector and its broker requirement as Kafka 0.10.0 or higher:
[Spark 3.5.3 Structured Streaming Kafka Integration](https://spark.apache.org/docs/3.5.3/structured-streaming-kafka-integration.html).
Kafka's official quick start documents the KRaft and Docker run modes:
[Apache Kafka 3.8 Quick Start](https://kafka.apache.org/38/getting-started/quickstart/).
The Mosquitto image is maintained by Eclipse and documents persistent
configuration/data paths:
[Eclipse Mosquitto container documentation](https://hub.docker.com/_/eclipse-mosquitto).

## Resource and operational assumptions

Reserve at least 4 CPU cores, 12 GiB RAM, and 30 GiB free disk for the complete
stack and a reduced seven-day backfill. The 12.096-million-event full backfill
must run in streaming/bulk batches and remain bounded-memory. The default live
demo rate is approximately 20 messages/second. Resource figures are planning
assumptions; acceptance reports must record measured peak memory, disk, and
duration on the actual test host.

`docker compose up --build` is the canonical start command. Runtime service
credentials are local `.env` values; `.env.example` contains placeholders
only. Published host ports are limited to the UI/entry points needed by the
demo. Kafka, MySQL, MongoDB, and Spark internals remain on the Compose network
unless a documented local debugging profile is explicitly enabled.

The versions above are pinned for reproducibility. A version upgrade must
update this matrix and run the complete Compose health, live-path, ETL, and
backfill acceptance checks. The user-provided assignment rubric and Topic 3
document are requirements inputs; this version matrix is an implementation
choice, not a claim that the lecturer requires these exact versions.
