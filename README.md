# Smart Irrigation Data Platform

**Mata Kuliah:** Pengolahan dan Integrasi Data (PID)
**Kelompok:** PID-D-09
**Topik:** 3 Varian B, Irigasi Lahan Terbuka

## 1. Anggota
- Akbar Bintang Kusuma
- Purnama Ramadhansyah
- Gandung Bisma Alvareza

Kontribusi tiap anggota dicatat apa adanya di `laporan.md`.

## 2. Deskripsi
26 perangkat simulasi (sensor tanah, stasiun cuaca, katup) pada 6 blok lahan.
- **Real-time:** Simulator > MQTT > Bridge > Kafka > Spark (window 5 dan 30 menit) > PostgreSQL > Grafana
- **Historis:** Kafka/backfill > MongoDB > Airflow (Pandas + data quality) > star schema > Grafana

## 3. Struktur
```text
docker-compose.yml
laporan.md, slides.pdf, naskah-video.md
refleksi/
src/app        simulator, bridge, pengarsip raw, dashboard Flask
src/spark      streaming
src/airflow    DAG, ETL, neraca air
src/sql        master data MySQL dan star schema
src/grafana    datasource dan dashboard otomatis
src/mosquitto  konfigurasi MQTT
src/assets     screenshot
tests/         tes logika
```

## 4. Menjalankan dari nol
Butuh Docker dengan Compose v2 dan internet saat pertama kali.

    git clone https://github.com/MarshallThe3rd/PID-D-09.git
    cd PID-D-09
    docker compose up -d --build

`.env` opsional (salin dari `.env.example` untuk mengubah password atau persentase data kotor).

| Layanan | Alamat |
|---|---|
| Grafana (tanpa login) | http://localhost:3000 |
| Airflow (user `admin`) | http://localhost:8088 |
| Dashboard Flask | http://localhost:5000 |

Password Airflow: `docker compose exec airflow cat standalone_admin_password.txt`

## 5. Pengujian per tahap
| Tahap | Perintah |
|---|---|
| Semua service | `docker compose ps -a` |
| Backfill | `docker compose logs backfill --tail 10` |
| Raw MongoDB | `docker compose exec mongo mongosh pid --quiet --eval "db.raw.countDocuments({source:'live'})"` |
| Streaming | `docker compose logs spark --tail 20` |
| Warehouse | `docker compose exec warehouse psql -U postgres -d dw -c "select * from dq_report order by day, kind"` |
| Logika (butuh pandas) | `python tests/test_logic.py` |

Reset total: `docker compose down -v`

`arsip/` (berisi `SPEC.md`, `HANDOVER.md`, dan `tickets/`) adalah arsip perencanaan; rancangannya berbeda dari sistem akhir.
