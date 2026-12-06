# Smart Irrigation Data Platform

**Mata Kuliah:** Pengolahan dan Integrasi Data (PID)
**Kelompok:** PID-D-09
**Topik:** 3 Varian B, Irigasi Lahan Terbuka

## 1. Anggota
- Akbar Bintang Kusuma (245150307111050)
- Purnama Ramadhansyah (245150301111018)
- Gandung Bisma Alvareza Priyono (245150300111034)

Berkas refleksi tiap anggota ada di [`refleksi/`](./refleksi/). Kontribusi tiap anggota dicatat apa adanya di `laporan.md` (bagian 10).

## 2. Deskripsi
Sistem ini menjawab tiga pertanyaan: blok lahan mana yang perlu diairi, berapa volumenya, dan kapan irigasi ditunda (misalnya saat hujan). Data berasal dari 26 perangkat simulasi (sensor tanah, stasiun cuaca, katup) pada 6 blok lahan, masing-masing mengirim 1 pesan per detik.

- **Real-time:** Simulator > MQTT > Bridge > Kafka > Spark (window 5 dan 30 menit) > PostgreSQL > Grafana dan dashboard Flask
- **Historis:** Backfill 7 hari dan Kafka > MongoDB (raw) > Airflow (Pandas + data quality) > star schema PostgreSQL > Grafana
- **Master data:** MySQL (blok, tanaman, perangkat, ambang per tanaman)
- **Neraca air:** ET0 Hargreaves, koefisien tanaman, hujan, irigasi, tunda saat hujan, dan cooldown (rumus lengkap di `laporan.md` bagian 7)

Diagram arsitektur ada di `laporan.md` bagian 2.

## 3. Struktur
```text
docker-compose.yml
README.md, laporan.md, slides.pdf, video-demo.link
refleksi/      refleksi individu (NIM_Nama.md)
arsip/         rencana awal (SPEC.md, HANDOVER.md, tickets/)
src/app        simulator, bridge MQTT ke Kafka, pengarsip raw, dashboard Flask
src/spark      streaming window 5 dan 30 menit
src/airflow    DAG etl_irigasi, ETL Pandas, data quality, neraca air
src/sql        master data MySQL dan star schema PostgreSQL
src/grafana    datasource dan dashboard otomatis
src/mosquitto  konfigurasi MQTT
src/assets     screenshot bukti
tests/         tes logika dan pengisi angka laporan
```

## 4. Menjalankan dari nol

### Prasyarat
- Git
- Docker dengan Compose v2, dan koneksi internet saat pertama kali (mengunduh image)
- Port kosong: `3000` (Grafana), `5000` (dashboard Flask), `8088` (Airflow)

### Langkah
    git clone https://github.com/MarshallThe3rd/PID-D-09.git
    cd PID-D-09
    docker compose up -d --build

Build pertama bisa memakan beberapa menit. Setelah itu tunggu sekitar 1 sampai 3 menit agar Airflow selesai start dan DAG pertama berjalan. `.env` bersifat opsional: salin dari `.env.example` bila ingin mengubah password atau persentase data kotor.

### Alamat layanan
| Layanan | Alamat | Catatan |
|---|---|---|
| Grafana | http://localhost:3000 | Tanpa login, dashboard irigasi langsung tampil |
| Airflow | http://localhost:8088 | User `admin` |
| Dashboard Flask | http://localhost:5000 | Tabel real-time dan historis |

Password Airflow:

    docker compose exec airflow cat standalone_admin_password.txt

### Yang tampil di Grafana
Atur rentang waktu ke **Last 7 days**. Dashboard menampilkan metrik real-time per blok, tren historis 7 hari, neraca air dan rekomendasi irigasi, ringkasan data kotor (disisipkan vs tertangkap), serta alert. Alert baru muncul setelah DAG pertama selesai.

## 5. Pengujian per tahap
Jalankan dari folder proyek setelah semua kontainer berjalan.

| Tahap | Perintah | Hasil yang diharapkan |
|---|---|---|
| Semua service | `docker compose ps -a` | Semua `Up`, `kafka`, `mysql`, `warehouse` berstatus `healthy`. `backfill` berstatus `Exited (0)`: normal karena tugas sekali jalan |
| Backfill 7 hari | `docker compose logs backfill --tail 10` | Satu baris per tanggal, berisi jumlah data kotor yang disisipkan (`null`, `time`, `range`, `dup`) |
| Raw MongoDB | `docker compose exec mongo mongosh pid --quiet --eval "db.raw.countDocuments({source:'live'})"` | Angka lebih dari 0 yang terus bertambah tiap dijalankan ulang |
| Streaming | `docker compose logs spark --tail 20` | Baris `WARN` dari Spark itu wajar. Yang perlu dicurigai hanya `ERROR` atau `Exception` |
| DAG Airflow | `docker compose exec airflow airflow dags list-runs -d etl_irigasi` | Run berstatus `success`. DAG berjalan terjadwal tiap 10 menit |
| Data quality | `docker compose exec warehouse psql -U postgres -d dw -c "select * from dq_report order by day, kind"` | Pada data backfill kolom `injected` dan `caught` sama untuk tiap jenis (`dup`, `null`, `range`, `time`); pada data live selisihnya kecil. Baris `invalid` bernilai 0 karena kategori cadangan |
| Logika (butuh pandas) | `python tests/test_logic.py` | Semua tes lolos, termasuk tunda saat hujan dan cooldown |

Reset total (menghapus semua data dan password Airflow lama): `docker compose down -v`

## 6. Data kotor
Simulator menyisipkan empat jenis data kotor: nilai kosong (`null`), duplikat (`dup`), di luar rentang fisik (`range`), dan format waktu salah (`time`, epoch atau WIB). ETL Pandas mendeteksi dan menanganinya, lalu mencatat jumlah yang disisipkan dan yang tertangkap di tabel `dq_report`. Pada data backfill angkanya cocok persis karena simulator menandai baris yang ia kotori dan ETL menghitung baris yang ia tolak. Pada data live ada selisih kecil (pesan yang diputar ulang atau belum sempat diproses, misalnya setelah layanan dihidupkan ulang). Ini bukti pipeline bekerja pada data simulasi, bukan klaim akurasi di dunia nyata.

## 7. Pemecahan masalah
| Gejala | Penyebab dan solusi |
|---|---|
| Halaman Airflow "This page isn't working" | Baru start. Tunggu 1 sampai 3 menit, cek `docker compose logs airflow --tail 40` |
| Grafana kosong atau error `no such file or directory` | Folder dashboard berubah saat kontainer berjalan (misalnya pindah branch). Jalankan `docker compose up -d --force-recreate grafana` |
| Lupa password Airflow | Perintah `cat standalone_admin_password.txt` di atas. Password baru dibuat setelah `down -v` |
| Port bentrok | Hentikan program lain di port 3000, 5000, atau 8088 |

## 8. Keterbatasan
- Backfill berinterval 60 detik, bukan data historis sungguhan.
- Neraca air belum terkalibrasi, dan rekomendasi irigasi belum menggerakkan katup.
- Tidak ada injeksi data terlambat (late data).
- ETL memproses ulang seluruh data pada tiap run.
- Penundaan saat hujan terbukti di tes logika, tetapi belum tentu muncul pada data simulasi.

## 9. Penggunaan AI
Bantuan AI dipakai selama pengerjaan dan diungkapkan di `laporan.md` bagian 11 serta pada pesan commit yang bertanda "dibantu AI".

Berkas di `arsip/` adalah arsip perencanaan awal (25 tiket); rancangannya berbeda dari sistem akhir.
