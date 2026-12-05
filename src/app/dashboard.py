import os
import psycopg2
from flask import Flask, render_template_string

app = Flask(__name__)
VIEWS = {
 "Real-time: rata-rata per zona (window 5 dan 30 menit)":
  "select window_min, window_start, zone_id, param, round(avg_value::numeric,2) rata2 from rt_agg "
  "where window_start > now() - interval '40 minutes' order by window_start desc, window_min, zone_id, param limit 60",
 "Real-time: alert":
  "select ts, zone_id, device_id, param, value from rt_alert order by ts desc limit 20",
 "Real-time: total air irigasi per blok (estimasi, window 30 menit)":
  "select window_start, zone_id, round((avg_value*30)::numeric,0) liter from rt_agg where window_min=30 "
  "and param='flow_lpm' order by window_start desc, zone_id limit 12",
 "Historis: rekomendasi irigasi":
  "select * from fact_recommendation order by date desc, zone_id limit 30",
 "Historis: air irigasi per zona per hari":
  "select date, zone_id, irrigation_l, deficit_mm from fact_irrigation order by date desc, zone_id limit 42",
 "Historis: zona paling sering di luar kondisi optimal":
  "select zone_id, sum(out_of_range) kali, sum(samples) sampel from fact_zone_hourly group by zone_id order by kali desc",
 "Data quality: disisipkan vs tertangkap":
  "select * from dq_report order by day desc, kind",
}
PAGE = """<!doctype html><meta charset=utf-8><meta http-equiv=refresh content=15><title>Irigasi 3B</title>
<style>body{font-family:sans-serif;margin:16px}table{border-collapse:collapse;margin-bottom:24px}
td,th{border:1px solid #ccc;padding:4px 8px}</style><h1>Dashboard Irigasi Lahan</h1>
{% for title, cols, rows in views %}<h3>{{title}}</h3><table><tr>{% for c in cols %}<th>{{c}}</th>{% endfor %}</tr>
{% for r in rows %}<tr>{% for v in r %}<td>{{v}}</td>{% endfor %}</tr>{% endfor %}</table>{% endfor %}"""


@app.route("/")
def index():
    con = psycopg2.connect(host="warehouse", dbname="dw", user="postgres", password=os.environ["DB_PASSWORD"])
    out = []
    with con, con.cursor() as cur:
        for title, q in VIEWS.items():
            cur.execute(q)
            out.append((title, [d[0] for d in cur.description], cur.fetchall()))
    con.close()
    return render_template_string(PAGE, views=out)


app.run(host="0.0.0.0", port=5000)
