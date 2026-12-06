# Laporan Akhir: Smart Irrigation Data Platform

| Mata kuliah | Pengolahan dan Integrasi Data (PID) |
|---|---|
| Kelompok | PID-D-09 |
| Topik | 3 Varian B — Irigasi Lahan Terbuka |

## 1. Ringkasan
Pengelola lahan perlu mengetahui blok mana yang perlu diairi, berapa volume air yang disarankan, dan kapan irigasi sebaiknya ditunda. Proyek ini membangun platform data simulasi untuk menjawab kebutuhan tersebut melalui pemantauan 26 perangkat pada 6 blok lahan. Telemetri diproses melalui jalur streaming dan historis, disimpan di warehouse, lalu ditampilkan di dashboard.

## 2. Arsitektur
Sistem memiliki dua jalur pemrosesan. Jalur real-time mengolah telemetri langsung dari Kafka dengan Spark, lalu menyimpan agregasi dan alert ke PostgreSQL. Jalur historis mengarsipkan pesan mentah di MongoDB; Airflow mengambilnya, membersihkan dan mengagregasikannya dengan Pandas, lalu memuat hasil serta rekomendasi ke PostgreSQL. MySQL menyimpan data master blok, tanaman, perangkat, dan ambang kelembapan.

```mermaid
flowchart LR
  S[Simulator] -->|telemetri live| M[MQTT]
  M --> B[Bridge] --> K[Kafka]
  K --> SP[Spark streaming]
  SP -->|agregasi dan alert| W[(PostgreSQL / warehouse)]
  K --> R[Raw consumer] --> MG[(MongoDB / data mentah)]
  S -.->|backfill 7 hari| MG
  MG --> A[Airflow + Pandas]
  MY[(MySQL / data master)] --> A
  A -->|hasil ETL dan rekomendasi| W
  W --> G[Grafana]
  W --> D[Dashboard Flask]
```

Kafka menerima aliran telemetri dari bridge. Spark menghitung agregasi dengan window 5 dan 30 menit serta membuat alert; raw consumer menyimpan pesan untuk ETL historis. DAG `etl_irigasi` dijadwalkan setiap 10 menit. Pada setiap run, DAG membaca data MongoDB dan master data MySQL, melakukan pembersihan serta perhitungan dengan Pandas, kemudian memuat ulang tabel warehouse. Dashboard Grafana dan Flask membaca hasil dari PostgreSQL.

## 3. Perangkat dan data
Simulator mengirim satu pesan per detik dari setiap perangkat. Jumlah 26 perangkat ini melampaui syarat minimal 20 perangkat pada Topik 3B.

| Jenis perangkat | Jumlah sistem (minimum topik) | Data yang dicatat |
|---|---:|---|
| Sensor tanah, kedalaman 10, 30, dan 60 cm (6 per kedalaman) | 18 (12) | Kelembapan tanah (`moisture_pct`) dan suhu tanah (`soil_temp_c`) |
| Stasiun cuaca | 2 (2) | Suhu udara (`air_temp_c`), kelembapan udara (`humidity_pct`), kecepatan angin (`wind_ms`), hujan (`rain_mm`), dan radiasi matahari (`solar_wm2`) |
| Katup irigasi | 6 (6) | Status katup (`valve_open`) dan debit (`flow_lpm`) |
| **Total** | **26** | |

Simulator membentuk siklus siang-malam pada suhu dan radiasi, serta kelembapan tanah yang menurun bertahap dan naik kembali mengikuti jadwal irigasi atau hujan buatan. Pola tersebut adalah data sintetis untuk pengujian, bukan hasil pengukuran lapangan.

Setiap pesan membawa identitas perangkat, jenis perangkat, blok, waktu, dan objek data. Contoh berikut menunjukkan satu pembacaan sensor tanah:

```json
{
  "device_id": "SOIL-01-10",
  "device_type": "soil",
  "zone_id": "BLOK-1",
  "timestamp": "2026-11-28T00:00:00Z",
  "data": {
    "moisture_pct": 25.1,
    "soil_temp_c": 25.2
  }
}
```

## 4. Model data warehouse
Warehouse menggunakan skema bintang untuk menghubungkan hasil pengukuran dan perhitungan dengan data zona, waktu, perangkat, dan tanaman.

```mermaid
erDiagram
  dim_zone ||--o{ fact_zone_hourly : zone_id
  dim_device ||--o{ fact_zone_hourly : device_id
  dim_time ||--o{ fact_zone_hourly : time_id
  dim_zone ||--o{ fact_irrigation : zone_id
  dim_zone ||--o{ fact_recommendation : zone_id
  dim_zone ||--|| dim_crop : zone_id
  dim_zone {
    text zone_id PK
  }
  dim_time {
    timestamp time_id PK
    date date
    int hour
  }
  dim_device {
    text device_id PK
    text device_type
    text zone_id
  }
  dim_crop {
    text zone_id PK
    text crop
    float area_m2
    float kc
    float moisture_min
    float moisture_max
    float deficit_threshold_mm
  }
  fact_zone_hourly {
    timestamp time_id FK
    text zone_id FK
    text device_id FK
    text param
    float avg_value
    int samples
    int out_of_range
  }
  fact_irrigation {
    date date
    text zone_id FK
    float et0_mm
    float rain_mm
    float irrigation_l
    float deficit_mm
  }
  fact_recommendation {
    date date
    text zone_id FK
    text status
    float volume_l
    float deficit_mm
    text reason
  }
```

`fact_zone_hourly` menyimpan rata-rata nilai per jam beserta jumlah sampel dan sampel kelembapan di luar rentang tanaman. `fact_irrigation` dan `fact_recommendation` menyimpan data per tanggal dan blok, sehingga warehouse dapat menjawab jumlah air aktual maupun rekomendasi per blok per hari. Tabel rekomendasi juga menyimpan status, volume, defisit, dan alasan pemicu. `dim_crop` memuat luas blok, koefisien tanaman (`Kc`), rentang kelembapan, dan ambang defisit. Tabel `dq_report` mencatat jumlah data kotor yang disisipkan dan tertangkap; tabel `rt_agg` dan `rt_alert` menyimpan hasil streaming.

## 5. Tampilan dashboard
Gambar berikut adalah tangkapan layar dashboard yang diberikan untuk laporan ini. Nilai dan waktu pada tangkapan layar merupakan cuplikan saat gambar diambil.

![Dashboard real-time kelembapan, suhu, estimasi air per blok, dan alert](src/assets/grafana-realtime-2026-12-05.jpeg)
*Gambar 1. Metrik real-time: kelembapan tanah dengan window 5 menit, suhu tanah dan estimasi air per blok dengan window 30 menit, serta alert.*

![Dashboard historis kelembapan, defisit, dan irigasi per blok](src/assets/grafana-historis-2026-12-05.jpeg)
*Gambar 2. Grafik historis kelembapan, defisit air, dan volume irigasi. Rentang waktu yang tampak pada tangkapan layar adalah Last 10 days.*

![Tabel rekomendasi irigasi per blok](src/assets/rekomendasi-irigasi-2026-12-05.jpeg)
*Gambar 3. Cuplikan tabel rekomendasi, termasuk status, volume, dan alasan.*

![Tabel zona di luar kondisi optimal dan kualitas data](src/assets/zona-dan-kualitas-data-2026-12-05.jpeg)
*Gambar 4. Jumlah sampel di luar kondisi optimal per zona serta data kualitas yang disisipkan dan tertangkap.*

## 6. Kualitas data
Simulator menyisipkan empat jenis data kotor. ETL mendeteksi anomali dan menerapkan penanganan yang sesuai sebelum hasil bersih dimuat ke warehouse.

| Jenis | Deteksi | Penanganan |
|---|---|---|
| Null | Nilai pengukuran kosong | Nilai tersebut dibuang |
| Duplikat | `device_id` dan waktu sama | Pesan duplikat dibuang |
| Di luar rentang | Nilai melampaui batas fisik parameter | Nilai tersebut dibuang |
| Format waktu | Epoch atau waktu yang tidak berakhiran `Z` | Waktu diparse dan dinormalkan ke UTC |

Jumlah data yang disisipkan dan tertangkap dicatat di `dq_report`. Angka yang sama menunjukkan bahwa, pada data simulasi ini, penanda dari simulator cocok dengan jumlah baris yang ditolak atau dinormalisasi oleh ETL. Hasil ini menguji alur pemrosesan, bukan membuktikan akurasi pada data lapangan.

<!--DQ-->
Diambil 06-12-2026 11:29 WIB. Hari berjalan dapat sedikit selisih karena data masih masuk.

| jenis | disisipkan | tertangkap |
|---|---|---|
| dup | 8937 | 8977 |
| invalid | 0 | 0 |
| null | 8908 | 8893 |
| range | 8937 | 8927 |
| time | 22112 | 22080 |
<!--/DQ-->

Pada data backfill, jumlah yang tertangkap sama persis dengan yang disisipkan. Pada data live ada selisih kecil, kemungkinan karena pesan yang diputar ulang atau belum diproses saat layanan dihidupkan ulang; penyebab pastinya belum diverifikasi.

## 7. Perhitungan neraca air dan rekomendasi
ET0 dihitung dengan metode Hargreaves dari suhu minimum dan maksimum harian serta radiasi ekstraterestrial. Suhu harian diestimasi dari persentil data suhu udara; inputnya berasal dari simulator.

```text
defisit_mm = max(0, defisit_sebelumnya + ET0 x Kc - hujan_mm - irigasi_mm)
irigasi_mm = irigasi_liter / luas_blok_m2
```

Pengurangan irigasi menggunakan satuan kedalaman air: satu liter per meter persegi setara dengan satu milimeter. Sistem membuat rekomendasi ketika defisit melewati ambang blok yang ditentukan berdasarkan tanaman. Jika hujan harian mencapai 2 mm atau lebih, rekomendasi ditunda; cooldown 2 hari membatasi pengulangan rekomendasi irigasi. Jika irigasi direkomendasikan, volumenya dihitung dari defisit dan luas blok. Alasan dan nilai pemicu dicatat agar hasil dapat ditelusuri.

<!--SIGNATURE-->
| status | jumlah | liter |
|---|---|---|
| IRIGASI | 16 | 108453 |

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

## 8. Temuan berbasis data
Temuan berikut dihitung dari warehouse. Nilainya merupakan cuplikan pada waktu pengisian laporan dan membantu membandingkan pola antarzona; temuan ini bukan pengukuran kebutuhan air yang tervalidasi di lapangan.

<!--TEMUAN-->
Diambil 06-12-2026 11:29 WIB dari warehouse.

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
BLOK-3 paling sering di luar rentang tanaman (56.0% sampel).

| blok | persen_di_luar_optimal |
|---|---|
| BLOK-3 | 56.0 |
| BLOK-4 | 23.5 |
| BLOK-1 | 6.7 |
| BLOK-2 | 0.3 |
| BLOK-5 | 0.3 |
| BLOK-6 | 0.0 |

### 8.3 Volume rekomendasi dibanding air yang diberikan
Total rekomendasi 108453 L, air diberikan simulator 25261 L. Rekomendasi tidak menggerakkan katup, sehingga selisih ini perlu dibaca sebagai bahan kalibrasi, bukan kebutuhan air yang pasti.
<!--/TEMUAN-->

### 8.4 Semua pelanggaran berupa kekeringan, dan rekomendasi belum menutupnya
Dari tabel `fact_zone_hourly` (kelembapan tanah per jam pada tiga kedalaman) yang dibandingkan dengan rentang optimal di `dim_crop`, seluruh pengukuran di luar rentang berada di bawah batas bawah tanaman. Tidak ada pengukuran di atas batas atas 45%.

| Blok | Tanaman | Batas bawah | Pengukuran di bawah batas | Persen | Rekomendasi irigasi | Total air (liter) |
|---|---|---:|---:|---:|---:|---:|
| BLOK-4 | cabai | 20% | 200 dari 513 | 39,0% | 3 | 19.911 |
| BLOK-3 | cabai | 20% | 158 dari 513 | 30,8% | 3 | 18.955 |
| BLOK-1 | jagung | 15% | 57 dari 513 | 11,1% | 3 | 24.123 |
| BLOK-2 | jagung | 15% | 0 dari 513 | 0% | 3 | 23.894 |
| BLOK-5 | kedelai | 18% | 0 dari 513 | 0% | 2 | 10.697 |
| BLOK-6 | kedelai | 18% | 0 dari 513 | 0% | 2 | 10.873 |

Blok cabai paling sering mengalami kondisi terlalu kering. Batas bawah kelembapannya paling tinggi (20%) dan ambang defisitnya paling rendah (8 mm), sehingga kondisi tersebut paling mudah tercapai. Namun, total air yang direkomendasikan untuk blok cabai lebih kecil daripada untuk blok jagung, meskipun jumlah rekomendasinya sama (3). BLOK-1 dan BLOK-2 sama-sama ditanami jagung dengan rentang kelembapan dan ambang defisit yang identik, tetapi hasilnya berbeda (11,1% dan 0% pengukuran di bawah batas). Perbedaan ini berasal dari perilaku simulasi per blok, bukan jenis tanaman.

Defisit neraca air dan kelembapan sensor merupakan dua ukuran terpisah yang belum dikalibrasi satu sama lain. Karena itu, rekomendasi irigasi belum tentu mencegah kelembapan turun di bawah batas bawah. Kalibrasi ambang defisit blok cabai merupakan langkah lanjutan yang paling jelas untuk diuji; ini masih dugaan, bukan hasil yang telah dibuktikan.

## 9. Pengujian, reproduksibilitas, dan keterbatasan
### Pengujian logika
Jalankan dari direktori proyek:

```bash
python tests/test_logic.py
```

Tes ini memeriksa logika neraca air, termasuk penundaan saat hujan dan cooldown rekomendasi.

### Menjalankan ulang pipeline
Untuk memulai dari kondisi bersih:

```bash
docker compose down -v
docker compose up -d --build
```

Backfill berjalan dalam interval 60 detik, sedangkan simulator live mengirim data setiap detik. Tunggu Airflow aktif dan DAG `etl_irigasi` menyelesaikan run pertamanya sebelum memeriksa tabel hasil.

### Keterbatasan
- Backfill berinterval 60 detik, bukan data historis sungguhan.
- Neraca air belum terkalibrasi, dan rekomendasi irigasi belum menggerakkan katup.
- Tidak ada injeksi data terlambat (late data).
- ETL memproses ulang seluruh data pada tiap run.
- Penundaan saat hujan terbukti di tes logika, tetapi belum tentu muncul pada data simulasi.

## 10. Kontribusi anggota
Berdasarkan riwayat commit Git di semua branch.

| Anggota | Kontribusi |
|---|---|
| Akbar Bintang Kusuma (penggerak utama) | Spesifikasi dan tiket; fondasi simulator, validasi telemetry, master data, agregasi coverage, dan chunk ETL; menjalankan, menguji, dan mengintegrasikan pipeline versi ringkas  serta Grafana |
| Purnama Ramadhansyah (Rama) | Riset dan kontrak perhitungan FAO-56 (TICKET-003); draf kebijakan event-time (TICKET-004); perancangan awal alur streaming/ET/neraca air/rekomendasi (TICKET-013–017) & data peserta README.md; penyusunan slides.pdf dan refleksi akhir |
| Gandung Bisma Alvareza (Alva) | Finalisasi kebijakan event-time; pemetaan rubrik; pencatatan keputusan dan tracker; perbaikan validasi master data |

Hasil riset FAO-56 dan sebagian kode awal tidak dipakai di versi akhir; tetap tersimpan di branch masing-masing.

## 11. Pernyataan penggunaan AI
Claude digunakan untuk menulis kode pipeline versi ringkas, tes, dashboard Grafana, dan kerangka dokumen. GitHub Copilot digunakan pada spesifikasi, tiket, dan kode awal. Anggota menjalankan sistem di lingkungan sendiri dan memeriksa hasilnya pada Airflow dan Grafana.
