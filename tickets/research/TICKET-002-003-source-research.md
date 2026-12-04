# TICKET-002 and TICKET-003 source research

**Status:** Evidence and proposals only. No decisions in this note are approved, no ticket status is changed, and SPEC.md remains authoritative and unchanged.

## TICKET-002 — Local stack and MQTT-to-Kafka bridge

### Compatibility evidence and candidate baseline

The versions below are a candidate for a reproducible, single-machine demonstration, not a production recommendation:

| Component | Candidate | Evidence and compatibility notes |
|---|---|---|
| Python runtime | Python 3.12 | Spark 4.3 supports Python 3.11+; Airflow 3.4 supports Python 3.11–3.14. Python 3.12 is in their overlap. [Spark 4.3 overview](https://spark.apache.org/docs/4.3.0/), [Airflow prerequisites](https://airflow.apache.org/docs/apache-airflow/stable/installation/prerequisites.html) |
| Java runtime | Java 21 | Spark 4.3 and Kafka 4.4 both list Java 21 as supported. This avoids selecting the newest supported Java version for a student stack. [Spark 4.3 overview](https://spark.apache.org/docs/4.3.0/), [Kafka 4.4 installation](https://kafka.apache.org/44/getting-started/installation/) |
| MQTT broker | Eclipse Mosquitto 2.1.4 | The project release feed lists 2.1.4 as the latest 2.1 release found in this research; verify the selected patch again when implementation is authorized. [Mosquitto release feed](https://mosquitto.org/blog/categories/releases/) |
| Kafka | Apache Kafka 4.4.0 | Kafka announced 4.4.0 on October 22, 2026. A one-node KRaft broker/controller is a candidate for this local demonstration; Kafka's KRaft documentation describes combined mode as a simpler setup for development, not as the recommended mode for critical deployments. [Kafka 4.4.0 announcement](https://kafka.apache.org/blog/2026/10/22/apache-kafka-4.4.0-release-announcement/), [KRaft documentation](https://kafka.apache.org/44/operations/kraft/) |
| Spark | Apache Spark 4.3.0 | Spark 4.3 supports Java 17/21/25, Scala 2.13, and Python 3.11+. Use the Spark 4.3 Kafka integration package built for Scala 2.13 with Spark 4.3. Its guide states a minimum broker version; it does not by itself certify this exact Spark/Kafka pair, so verify Spark 4.3 ↔ Kafka 4.4 with a local integration smoke test before pinning the pair. [Spark 4.3 overview](https://spark.apache.org/docs/4.3.0/), [Structured Streaming Kafka integration](https://spark.apache.org/docs/4.3.0/streaming/structured-streaming-kafka-integration.html) |
| MySQL | MySQL 8.4 LTS, latest patch | MySQL identifies 8.4 as an LTS release. Airflow 3.4 lists MySQL 8.4 as a supported metadata database, and Grafana's MySQL data source supports MySQL 5.7 and newer. [MySQL LTS policy](https://dev.mysql.com/blog-archive/introducing-mysql-innovation-and-long-term-support-lts-versions/), [Airflow prerequisites](https://airflow.apache.org/docs/apache-airflow/stable/installation/prerequisites.html), [Grafana MySQL data source](https://grafana.com/docs/grafana/latest/datasources/mysql/) |
| MongoDB Community | 8.0.x latest patch is the conservative candidate; compare with 9.0.x before approval | MongoDB describes 8.0 as a major release supported for on-premises deployments, while its Community Docker instructions currently show a 9.0 image. MongoDB 5.0+ images require AVX support, so host CPU compatibility must be checked. The preferred major version and support runway remain unapproved. [MongoDB 8.0 release notes](https://www.mongodb.com/docs/manual/release-notes/8.0/), [Community Docker instructions](https://www.mongodb.com/docs/manual/administration/install-community-docker/) |
| Airflow | Apache Airflow 3.4.0 | Airflow 3.4 supports Python 3.11–3.14 and MySQL 8.4. Its prerequisite guidance recommends at least 4 GB RAM; that is a lower-bound warning for Airflow alone, not evidence that the full stack fits in 4 GB. [Airflow prerequisites](https://airflow.apache.org/docs/apache-airflow/stable/installation/prerequisites.html) |
| Grafana | Grafana 13.1.x as a low-friction candidate | The MySQL data source is built into Grafana through 13.1 and supports MySQL 5.7+. From Grafana 13.2 it is packaged as a standalone plugin (preinstalled but separately updated), adding a plugin-version/update consideration. [Grafana MySQL data source](https://grafana.com/docs/grafana/latest/datasources/mysql/) |

Using one MySQL server for the three SPEC databases is compatible with the stack. Airflow also needs its own metadata database; keeping it isolated as a fourth logical database on that same MySQL server would avoid adding another database service, but the SPEC currently names three databases. Whether to authorize a separate `airflow_meta` database, use another supported metadata service, or retain a development-only alternative is unresolved.

### Bridge and broker proposal

**Candidate:** a small custom Python subscriber/producer bridge using Eclipse Paho MQTT and a Kafka producer client, rather than a generic connector.

- Paho supports MQTT 3.1/3.1.1/5.0 and offers `manual_ack=True`, allowing the bridge to acknowledge an incoming QoS 1 message only after downstream processing has completed. [Paho client documentation](https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html)
- The bridge should await a successful Kafka delivery acknowledgement before manually acknowledging MQTT. Kafka producer `acks=all` is the strongest producer acknowledgement setting documented by Confluent's Kafka client guide. [Kafka producer acknowledgement documentation](https://docs.confluent.io/platform/current/clients/producer.html)
- A crash after Kafka accepts a record but before MQTT is acknowledged can still cause redelivery and a duplicate Kafka record. That is consistent with the SPEC's at-least-once contract; `message_id` must remain the application-level deduplication key.
- At the specified 20 messages/second, a small bridge is operationally plausible and offers explicit control over IDs, error handling, retries, and acknowledgement order. A connector may reduce custom code but adds plugin/version compatibility and less direct control over that boundary.
- A single combined KRaft broker/controller is the simplest Kafka mode for local development. It is not a high-availability topology and must not be described as production-ready.

The following choices remain open for approval:

1. **Bridge implementation:** custom Python bridge (recommended for explicit QoS 1 → Kafka acknowledgement handling) versus a connector.
2. **Kafka partitions:** one partition gives a simple global log order; multiple partitions keyed by `device_id` permit per-device ordering and parallelism. At this demonstration rate, throughput does not require multiple partitions. The selected event-time tie-breaking policy may also affect the choice.
3. **Kafka retention:** the SPEC's seven-day backfill reads MongoDB, not Kafka. Kafka retention therefore needs to cover the intended live replay/recovery window, which has not been specified.
4. **Airflow metadata:** whether an isolated fourth logical database may be added to the existing MySQL service.
5. **MongoDB major version and exact patch pins:** confirm the target computer's CPU/OS support, then pin exact image versions at implementation time.
6. **Resource budget:** test the complete stack on the intended student/lecturer machine; the cited Airflow minimum is not a full-stack capacity estimate.

No broker mode, partition count, retention period, service version, or bridge has been selected by this research.

## TICKET-003 — Initial FAO-56 findings

### Method distinction established by FAO-56

FAO-56 defines separate daily and hourly FAO Penman–Monteith procedures:

- The daily method (Eq. 6) reports ET₀ in mm/day and requires daily maximum/minimum air temperature, mean actual vapour pressure, 24-hour mean wind speed at 2 m, and net radiation. Daily soil heat flux may generally be ignored for the reference grass surface. [FAO-56, Chapter 4](https://www.fao.org/4/X0490E/x0490e08.htm)
- The hourly method (Eq. 53) reports ET₀ in mm/hour and uses hourly net radiation and soil heat flux, mean hourly temperature, actual vapour pressure, and 2 m wind speed. FAO says the formula and meteorological-data procedures must be adjusted for hourly or shorter time steps; hourly soil heat flux is important. [FAO-56, Chapter 4](https://www.fao.org/4/X0490E/x0490e08.htm)
- With relative humidity inputs, FAO's hourly method derives hourly actual vapour pressure from mean hourly RH and saturation vapour pressure at mean hourly temperature (Eq. 54). The daily examples use daily max/min temperature and relative-humidity methods to derive saturation and actual vapour pressure. These are not interchangeable aggregation recipes. [FAO-56, Chapter 4](https://www.fao.org/4/X0490E/x0490e08.htm)
- FAO's hourly net-radiation procedure uses hourly extraterrestrial radiation and different longwave-radiation treatment, including a nighttime cloudiness approximation. Applying the daily radiation calculation unchanged to each hour would not follow that procedure. [FAO-56, Chapter 4](https://www.fao.org/4/X0490E/x0490e08.htm)

This supports the SPEC's requirement to keep provisional hourly ET₀ and finalized daily ET₀ as independent calculations. It does not settle the project's exact input mapping or implementation choices.

### Mapping issues for the approved telemetry

The SPEC's weather station reports one-second interval records with `air_temp_c`, `humidity_pct`, `wind_ms`, and `solar_wm2`; the site assumptions specify elevation 500 m and wind measured at 2 m. The telemetry already matches FAO's standard 2 m wind height, so no wind-height correction is indicated unless the approved sensor metadata changes. FAO provides atmospheric-pressure calculation from elevation and the psychrometric constant from pressure. [SPEC §§4.2, 5.2–5.3](../../SPEC.md), [FAO-56, Chapters 3–4](https://www.fao.org/4/X0490E/x0490e08.htm)

The following transformations or assumptions still require a decision:

1. **Solar energy:** convert interval-average `solar_wm2` to hourly solar energy using the interval durations and coverage rules; the exact integration and partial-hour policy are not approved.
2. **Daily temperature and humidity:** derive `Tmax`, `Tmin`, mean temperature, and daily actual vapour pressure from the high-frequency records. The accepted humidity method and required coverage remain open.
3. **Hourly vapour pressure and radiation:** apply the hourly FAO procedures, including the treatment of hourly net longwave radiation and nighttime cloudiness.
4. **Hourly soil heat flux:** FAO treats `G` as important hourly, unlike the usual daily approximation. Choose and test the applicable hourly procedure rather than silently setting it to zero.
5. **Site coordinates:** the SPEC supplies latitude and elevation, but the hourly extraterrestrial-radiation procedure also needs solar-time/location information. Confirm the longitude/time-zone configuration used for that calculation.
6. **Coverage and missing inputs:** enforce the SPEC's 90% ET₀ coverage threshold only after deciding exactly which measurements and intervals form each hourly/daily denominator. Do not substitute zero or emit a plausible ET₀ result for inadequate coverage.
7. **Reference verification:** TICKET-003 requires numeric input vectors, expected results, calculation steps, source citations, and explicitly approved tolerances for both time scales. These vectors and tolerances are not yet produced or approved, so TICKET-015 is not independently testable.

### TICKET-003 next decision work

After TICKET-001 fixes the canonical envelope and representation indicators, propose the exact hourly and daily aggregation/input rules, document unit conversions, and build hand-checkable numerical reference vectors from FAO-56 examples or independently calculated cases. Then obtain explicit approval for the vectors and tolerances before considering TICKET-003 complete. No production calculation code is authorized.

## Sources

- [FAO-56, Chapter 4 — Determination of ETo](https://www.fao.org/4/X0490E/x0490e08.htm)
- [Apache Kafka 4.4.0 release announcement](https://kafka.apache.org/blog/2026/10/22/apache-kafka-4.4.0-release-announcement/)
- [Apache Kafka 4.4 KRaft documentation](https://kafka.apache.org/44/operations/kraft/)
- [Apache Spark 4.3.0 documentation](https://spark.apache.org/docs/4.3.0/)
- [Apache Spark Structured Streaming Kafka integration](https://spark.apache.org/docs/4.3.0/streaming/structured-streaming-kafka-integration.html)
- [Apache Airflow installation prerequisites](https://airflow.apache.org/docs/apache-airflow/stable/installation/prerequisites.html)
- [Eclipse Mosquitto release feed](https://mosquitto.org/blog/categories/releases/)
- [Eclipse Paho MQTT Python client documentation](https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html)
- [MySQL Innovation and LTS releases](https://dev.mysql.com/blog-archive/introducing-mysql-innovation-and-long-term-support-lts-versions/)
- [MongoDB 8.0 release notes](https://www.mongodb.com/docs/manual/release-notes/8.0/)
- [MongoDB Community Docker instructions](https://www.mongodb.com/docs/manual/administration/install-community-docker/)
- [Grafana MySQL data source documentation](https://grafana.com/docs/grafana/latest/datasources/mysql/)
- [Kafka producer documentation — acknowledgements](https://docs.confluent.io/platform/current/clients/producer.html)
