# PID 3B - Irigasi Lahan Terbuka

## Menjalankan
    cp .env.example .env
    docker compose up --build
Butuh internet saat pertama kali (unduh image dan connector Spark-Kafka).

- Dashboard: http://localhost:5000
- Airflow: http://localhost:8088 (user `admin`, password: `docker compose exec airflow cat standalone_admin_password.txt`)
- Data historis tampil setelah DAG `etl_irigasi` sukses (tiap 10 menit, atau klik Trigger).

## Cek per tahap
    docker compose logs backfill
    docker compose exec mongo mongosh pid --eval "db.raw.countDocuments({source:'live'})"
    docker compose logs spark --tail 30

## Tes logika tanpa Docker (butuh pandas)
    python tests/test_logic.py

## Reset
    docker compose down -v

## Keputusan desain
- 20 perangkat: 12 sensor tanah (6 blok x kedalaman 10 dan 30 cm), 2 cuaca, 6 katup.
- Live 1 pesan/detik/perangkat. Backfill 7 hari dengan interval 60 detik agar ringan.
- `rain_mm` diperlakukan sebagai intensitas (mm/jam).
- 4 data kotor: null, duplikat, di luar rentang, format waktu.
- Neraca air harian (UTC): defisit = max(0, kemarin + ET0*Kc - hujan - irigasi). Tunda jika hujan >= 2 mm, cooldown 2 hari.

- Grafana: http://localhost:3000
