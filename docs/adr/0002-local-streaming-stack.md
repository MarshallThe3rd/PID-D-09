# Single-node local streaming stack

We use a pinned, single-node local stack with Apache Kafka in KRaft mode and a
small Python MQTT-to-Kafka bridge. This keeps the required Kafka/Spark path
reproducible on a student machine without a paid connector or ZooKeeper, while
accepting that a single broker has no high availability; exact versions and
compatibility checks live in `docs/architecture-decisions.md`.
