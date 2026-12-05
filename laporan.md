# Laporan Akhir: Smart Irrigation Data Platform (PID-D-09, Topik 3B)

## 1. Ringkasan dan masalah
Pengelola lahan perlu memantau kelembaban tanah dan cuaca, lalu memutuskan blok mana yang perlu diairi dan berapa volumenya. Sistem ini mensimulasikan 20 perangkat pada 6 blok.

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
```

## 3. Perangkat dan skema pesan
| Perangkat | Jumlah | Field |
|---|---|---|
| Sensor tanah (10 dan 30 cm) | 12 | moisture_pct, soil_temp_c |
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
Tulis tanggal dan jam pengambilan yang sebenarnya.
| Item | Bukti |
|---|---|
| Semua service berjalan | [ISI screenshot, tanggal] |
| MongoDB dan agregat Spark | [ISI] |
| DAG Airflow sukses | [ISI] |
| Grafana real-time dan historis | [ISI] |

## 6. Data quality
| Jenis | Penanganan | Disisipkan | Tertangkap |
|---|---|---:|---:|
| Null | nilai dibuang | [ISI] | [ISI] |
| Duplikat | pesan dibuang | [ISI] | [ISI] |
| Di luar rentang | nilai dibuang | [ISI] | [ISI] |
| Format waktu (epoch, WIB) | dinormalkan ke UTC | [ISI] | [ISI] |

Query: `select kind, sum(injected), sum(caught) from dq_report group by kind;`

## 7. Tantangan signature: neraca air
ET0 Hargreaves. defisit = max(0, kemarin + ET0 x Kc - hujan - irigasi). Rekomendasi bila defisit melewati ambang blok, ditunda bila hujan >= 2 mm, cooldown 2 hari. Data pemicu ada di kolom reason.

Query: `select * from fact_recommendation order by date, zone_id;`

[ISI contoh rekomendasi dan screenshot]

## 8. Tiga temuan berbasis data
Jalankan query, tempel hasilnya, tulis artinya dengan kata sendiri.

1. Total air per blok: `select zone_id, round(sum(irrigation_l)) from fact_irrigation group by 1 order by 2 desc;`
2. Rekomendasi dibanding air diberikan: `select (select sum(volume_l) from fact_recommendation) rekomendasi, (select sum(irrigation_l) from fact_irrigation) diberikan;`
3. Kelembaban rata-rata per blok: `select zone_id, round(avg(avg_value)::numeric,1) from fact_zone_hourly where param='moisture_pct' group by 1 order by 2;`

## 9. Pengujian, reprodusibilitas, dan keterbatasan
- Tes logika: `python tests/test_logic.py`. Tes dari nol: [ISI hasil]
- Backfill berinterval 60 detik (live 1 detik).
- Sensor kedalaman 60 cm belum ada.
- Alert streaming memakai batas tetap 15-45%.
- Neraca air belum terkalibrasi dengan model kelembaban simulator; rekomendasi tidak menggerakkan katup.

## 10. Kontribusi anggota
[ISI apa adanya sesuai pekerjaan nyata]

## 11. Pernyataan penggunaan AI
Claude digunakan untuk menulis kode pipeline versi ringkas, tes, dashboard Grafana, dan kerangka dokumen. GitHub Copilot digunakan pada spesifikasi, tiket, dan kode awal. [ISI apa yang diperiksa dan diubah sendiri]
