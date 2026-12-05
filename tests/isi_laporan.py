"""Isi bagian otomatis laporan.md dengan hasil nyata dari warehouse. Aman dijalankan ulang."""
import csv, io, pathlib, re, subprocess
from datetime import datetime, timedelta, timezone

def q(sql):
    r = subprocess.run(["docker", "compose", "exec", "-T", "warehouse", "psql", "-U", "postgres", "-d", "dw",
                        "--csv", "-c", sql], capture_output=True, text=True, check=True)
    return list(csv.reader(io.StringIO(r.stdout)))

def table(rows):
    return "\n".join(["| " + " | ".join(rows[0]) + " |", "|" + "---|" * len(rows[0])] +
                     ["| " + " | ".join(r) + " |" for r in rows[1:]])

def need(rows):
    if len(rows) < 2:
        raise SystemExit("Data warehouse masih kosong. Jalankan DAG etl_irigasi dulu.")
    return rows

dq = need(q("select kind jenis, sum(injected) disisipkan, sum(caught) tertangkap from dq_report group by 1 order by 1"))
rec = need(q("select date tanggal, zone_id blok, status, round(volume_l::numeric) liter, reason pemicu from fact_recommendation order by date, zone_id limit 8"))
recsum = need(q("select status, count(*) jumlah, round(sum(volume_l)::numeric) liter from fact_recommendation group by 1 order by 1"))
water = need(q("select zone_id blok, round(sum(irrigation_l)::numeric) liter from fact_irrigation group by 1 order by 2 desc"))
out = need(q("select zone_id blok, round(100.0*sum(out_of_range)/sum(samples),1) persen_di_luar_optimal from fact_zone_hourly where param='moisture_pct' group by 1 order by 2 desc"))
tot = need(q("select round(coalesce((select sum(volume_l) from fact_recommendation),0)::numeric) rekomendasi, round(sum(irrigation_l)::numeric) diberikan from fact_irrigation"))

stamp = datetime.now(timezone(timedelta(hours=7))).strftime("%d-%m-%Y %H:%M WIB")
blocks = {
 "DQ": f"Diambil {stamp}. Hari berjalan dapat sedikit selisih karena data masih masuk.\n\n" + table(dq),
 "SIGNATURE": table(recsum) + "\n\nContoh rekomendasi:\n\n" + table(rec),
 "TEMUAN": f"""Diambil {stamp} dari warehouse.

### 8.1 Air irigasi tidak merata antar blok
{water[1][0]} menerima air terbanyak ({water[1][1]} L), {water[-1][0]} paling sedikit ({water[-1][1]} L).

{table(water)}

### 8.2 Waktu di luar kondisi optimal berbeda antar blok
{out[1][0]} paling sering di luar rentang tanaman ({out[1][1]}% sampel).

{table(out)}

### 8.3 Volume rekomendasi dibanding air yang diberikan
Total rekomendasi {tot[1][0]} L, air diberikan simulator {tot[1][1]} L. Rekomendasi tidak menggerakkan katup, sehingga selisih ini perlu dibaca sebagai bahan kalibrasi, bukan kebutuhan air yang pasti.""",
}
p = pathlib.Path("laporan.md")
s = p.read_text()
for k, v in blocks.items():
    s = re.sub(f"<!--{k}-->.*?<!--/{k}-->", lambda m: f"<!--{k}-->\n{v}\n<!--/{k}-->", s, flags=re.S)
p.write_text(s)
print("laporan.md terisi", stamp)
