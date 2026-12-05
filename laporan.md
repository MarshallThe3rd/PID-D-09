# Laporan Akhir: Smart Irrigation Data Platform (PID-D-09, Topik 3B)

## 1. Ringkasan dan masalah
Pengelola lahan perlu memantau kelembaban tanah dan cuaca, lalu memutuskan blok mana yang perlu diairi dan berapa volumenya. Sistem ini mensimulasikan 26 perangkat pada 6 blok.

## 2. Arsitektur
```mermaid
flowchart LR
  S[Simulator] --> M[MQTT] --> B[Bridge] --> K[Kafka]
  K --> SP[Spark] --> W[(PostgreSQL)]
  K --> R[Raw consumer] --> MG[(MongoDB)]
  S -. backfill 7 hari .-> MG
  MG --> A[Airflow + Pandas] --> W
  MY[(MySQL master)] --> A
  W --> G[Grafana]
  W --> D[Dashboard Flask]
```

## 3. Perangkat dan skema pesan
| Perangkat | Jumlah | Field |
|---|---|---|
| Sensor tanah (10, 30, 60 cm) | 18 | moisture_pct, soil_temp_c |
| Stasiun cuaca | 2 | air_temp_c, humidity_pct, wind_ms, rain_mm, solar_wm2 |
| Katup irigasi | 6 | valve_open, flow_lpm |

```json
{"device_id":"SOIL-01-10","device_type":"soil","zone_id":"BLOK-1","timestamp":"2026-11-28T00:00:00Z","data":{"moisture_pct":25.1,"soil_temp_c":25.2}}
```

## 4. Star schema
```mermaid
erDiagram
  dim_zone ||--o{ fact_zone_hourly : zone_id
  dim_time ||--o{ fact_zone_hourly : time_id
  dim_zone ||--o{ fact_irrigation : zone_id
  dim_zone ||--o{ fact_recommendation : zone_id
```
Dimensi lain: dim_crop (ambang per tanaman) dan dim_device.

## 5. Bukti progres
Screenshot disimpan di `src/assets/`. Riwayat commit di GitHub menunjukkan waktu pengerjaan sebenarnya; pipeline versi ringkas masuk pada 5 Desember 2026.

![Status semua layanan Docker](src/assets/docker-ps.png)
*Gambar 1. Semua layanan berjalan lewat `docker compose up`.*

![DAG etl_irigasi di Airflow](src/assets/airflow-dag.png)
*Gambar 2. DAG `etl_irigasi` dengan run berstatus sukses.*

![Dashboard Grafana real-time](src/assets/grafana-realtime.png)
*Gambar 3. Dashboard real-time.*

![Dashboard Grafana historis 7 hari](src/assets/grafana-historis.png)
*Gambar 4. Dashboard historis 7 hari.*

![Neraca air dan rekomendasi irigasi](src/assets/neraca-air.png)
*Gambar 5. Neraca air dan rekomendasi irigasi.*

## 6. Data quality
| Jenis | Cara deteksi | Penanganan |
|---|---|---|
| Null | nilai kosong | nilai dibuang |
| Duplikat | device_id dan waktu sama | pesan dibuang |
| Di luar rentang | batas fisik | nilai dibuang |
| Format waktu (epoch, WIB) | bukan ISO berakhiran Z | dinormalkan ke UTC |

<!--DQ-->
Diambil 05-12-2026 20:14 WIB. Hari berjalan dapat sedikit selisih karena data masih masuk.

| jenis | disisipkan | tertangkap |
|---|---|---|
| dup | 5680 | 5680 |
| invalid | 0 | 0 |
| null | 5667 | 5667 |
| range | 5683 | 5683 |
| time | 13980 | 13980 |
<!--/DQ-->

## 7. Tantangan signature: neraca air
ET0 Hargreaves dari suhu minimum, maksimum, dan radiasi ekstraterestrial. `defisit = max(0, kemarin + ET0 x Kc - hujan - irigasi)`. Rekomendasi dibuat bila defisit melewati ambang blok, ditunda bila hujan >= 2 mm, dengan cooldown 2 hari. Data pemicu disimpan di kolom reason. Aturan tunda dan cooldown juga diuji di `tests/test_logic.py`.

<!--SIGNATURE-->
| status | jumlah | liter |
|---|---|---|
| IRIGASI | 12 | 70913 |

Contoh rekomendasi:

| tanggal | blok | status | liter | pemicu |
|---|---|---|---|---|
| 2026-11-30 | BLOK-1 | IRIGASI | 6166 | defisit 12.3 mm > ambang 10.0 mm; ET0 6.2 mm, hujan 0.0 mm |
| 2026-11-30 | BLOK-4 | IRIGASI | 5549 | defisit 11.1 mm > ambang 8.0 mm; ET0 6.2 mm, hujan 0.0 mm |
| 2026-12-01 | BLOK-2 | IRIGASI | 7515 | defisit 15.0 mm > ambang 10.0 mm; ET0 6.2 mm, hujan 0.0 mm |
| 2026-12-01 | BLOK-3 | IRIGASI | 6452 | defisit 12.9 mm > ambang 8.0 mm; ET0 6.2 mm, hujan 0.0 mm |
| 2026-12-01 | BLOK-5 | IRIGASI | 5559 | defisit 11.1 mm > ambang 9.0 mm; ET0 6.2 mm, hujan 0.0 mm |
| 2026-12-01 | BLOK-6 | IRIGASI | 5689 | defisit 11.4 mm > ambang 9.0 mm; ET0 6.2 mm, hujan 0.0 mm |
| 2026-12-03 | BLOK-1 | IRIGASI | 7585 | defisit 15.2 mm > ambang 10.0 mm; ET0 6.2 mm, hujan 0.0 mm |
| 2026-12-03 | BLOK-2 | IRIGASI | 5899 | defisit 11.8 mm > ambang 10.0 mm; ET0 6.2 mm, hujan 0.0 mm |
<!--/SIGNATURE-->

## 8. Tiga temuan berbasis data
<!--TEMUAN-->
Diambil 05-12-2026 20:14 WIB dari warehouse.

### 8.1 Air irigasi tidak merata antar blok
BLOK-4 menerima air terbanyak (5474 L), BLOK-2 paling sedikit (3490 L).

| blok | liter |
|---|---|
| BLOK-4 | 5474 |
| BLOK-1 | 5453 |
| BLOK-3 | 3655 |
| BLOK-5 | 3617 |
| BLOK-6 | 3571 |
| BLOK-2 | 3490 |

### 8.2 Waktu di luar kondisi optimal berbeda antar blok
BLOK-4 paling sering di luar rentang tanaman (37.0% sampel).

| blok | persen_di_luar_optimal |
|---|---|
| BLOK-4 | 37.0 |
| BLOK-3 | 33.9 |
| BLOK-1 | 10.5 |
| BLOK-2 | 0.5 |
| BLOK-5 | 0.4 |
| BLOK-6 | 0.0 |

### 8.3 Volume rekomendasi dibanding air yang diberikan
Total rekomendasi 70913 L, air diberikan simulator 25261 L. Rekomendasi tidak menggerakkan katup, sehingga selisih ini perlu dibaca sebagai bahan kalibrasi, bukan kebutuhan air yang pasti.
<!--/TEMUAN-->

## 9. Pengujian, reprodusibilitas, dan keterbatasan
- Tes logika: `python tests/test_logic.py`.
- Reset dan jalankan dari nol: `docker compose down -v` lalu `docker compose up -d --build`.
- Backfill berinterval 60 detik (live 1 detik).
- Parameter kelembaban simulator diatur agar sebagian waktu berada di bawah minimum tanaman.
- Alert memakai ambang dim_crop, sehingga baru aktif setelah DAG pertama sukses.
- Neraca air belum terkalibrasi dengan model kelembaban; rekomendasi tidak menggerakkan katup.

## 10. Kontribusi anggota
Berdasarkan riwayat commit Git di semua branch.

| Anggota | Kontribusi |
|---|---|
| Akbar Bintang Kusuma (penggerak utama) | Spesifikasi dan tiket; fondasi simulator, validasi telemetry, master data, agregasi coverage, dan chunk ETL; menjalankan, menguji, dan mengintegrasikan pipeline versi ringkas (kode dibantu AI) serta Grafana |
| Purnama Ramadhansyah (Rama) | Riset dan kontrak perhitungan FAO-56; draf kebijakan event-time |
| Gandung Bisma Alvareza (Alva) | Finalisasi kebijakan event-time; pemetaan rubrik; pencatatan keputusan dan tracker; perbaikan validasi master data |

Hasil riset FAO-56 dan sebagian kode awal tidak dipakai di versi akhir; tetap tersimpan di branch masing-masing.

## 11. Pernyataan penggunaan AI
Claude digunakan untuk menulis kode pipeline versi ringkas, tes, dashboard Grafana, dan kerangka dokumen. GitHub Copilot digunakan pada spesifikasi, tiket, dan kode awal. Anggota menjalankan sistem di lingkungan sendiri dan memeriksa hasilnya pada Airflow dan Grafana.
