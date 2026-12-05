# Smart Irrigation Data Platform
PID-D-09, Topik 3B Irigasi Lahan Terbuka

---
## Masalah
Blok mana perlu diairi, berapa volumenya, dan kapan ditunda?

---
## Arsitektur
Simulator > MQTT > Bridge > Kafka > Spark > PostgreSQL > Grafana
Kafka > MongoDB > Airflow (Pandas) + MySQL > star schema

---
## Perangkat
18 sensor tanah (6 blok x 10/30/60 cm), 2 stasiun cuaca, 6 katup

---
## Data quality
Null, duplikat, di luar rentang, format waktu
(tempel tabel dari laporan bagian 6)

---
## Star schema
Fakta: zone_hourly, irrigation, recommendation
Dimensi: zone, crop, device, time

---
## Neraca air
ET0 Hargreaves; defisit = kemarin + ET0 x Kc - hujan - irigasi
Tunda saat hujan, cooldown 2 hari

---
## Demo
Grafana real-time dan historis, DAG Airflow

---
## Tiga temuan
(salin dari laporan bagian 8)

---
## Keterbatasan dan penggunaan AI
Neraca air belum terkalibrasi; backfill 60 detik; dibantu Claude dan Copilot
