import os
from datetime import datetime, date, timezone
from airflow import DAG
from airflow.operators.python import PythonOperator


def etl():
    import pandas as pd, pymysql, psycopg2
    from psycopg2.extras import execute_values
    from pymongo import MongoClient
    from logic import clean, water_balance

    pw = os.environ["DB_PASSWORD"]
    mongo = MongoClient("mongodb://mongo:27017").pid
    my = pymysql.connect(host="mysql", user="root", password=pw, database="master",
                         cursorclass=pymysql.cursors.DictCursor)
    with my.cursor() as c:
        c.execute("select * from blocks order by zone_id")
        blocks = c.fetchall()
        c.execute("select * from devices")
        devices = c.fetchall()
    limits = {b["zone_id"]: (b["moisture_min"], b["moisture_max"]) for b in blocks}
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    hourly, daily, report = [], [], []
    for day in sorted(d for d in mongo.raw.distinct("day") if d != "invalid"):
        injected = mongo.dq_injected.find_one({"_id": day}) or {}
        df, caught = clean(x["payload"] for x in mongo.raw.find({"day": day}, {"payload": 1}))
        report += [(day, k, injected.get(k, 0), int(v)) for k, v in caught.items()]
        if df.empty:
            continue
        lo = df.zone_id.map(lambda z: limits.get(z, (None, None))[0])
        hi = df.zone_id.map(lambda z: limits.get(z, (None, None))[1])
        df["out"] = (df.param == "moisture_pct") & ((df.value < lo.astype(float)) | (df.value > hi.astype(float)))
        df["hour"] = df.ts.dt.floor("h")
        g = df.groupby(["hour", "zone_id", "device_id", "param"]).agg(
            a=("value", "mean"), n=("value", "size"), o=("out", "sum")).reset_index()
        hourly += [(r.hour.to_pydatetime(), r.zone_id, r.device_id, r.param, float(r.a), int(r.n), int(r.o))
                   for r in g.itertuples()]
        if day >= today:          # neraca air hanya untuk hari yang sudah lengkap
            continue
        w = df[df.param == "air_temp_c"].value
        if w.empty:
            continue
        rain = df[df.param == "rain_mm"].value.mean()        # mm/jam -> mm/hari
        flow = df[df.param == "flow_lpm"].groupby(df.zone_id).value.mean() * 1440
        daily.append({"date": date.fromisoformat(day), "tmin": float(w.quantile(.01)), "tmax": float(w.quantile(.99)),
                      "rain_mm": 0.0 if pd.isna(rain) else float(rain * 24),
                      "irrigation_l": {k: float(v) for k, v in flow.items()}})
    irrigation, recs = water_balance(daily, blocks)

    pg = psycopg2.connect(host="warehouse", dbname="dw", user="postgres", password=pw)
    with pg, pg.cursor() as c:    # satu transaksi, aman dijalankan ulang
        c.execute("truncate fact_zone_hourly, fact_irrigation, fact_recommendation, dq_report, "
                  "dim_time, dim_device, dim_crop, dim_zone")
        def put(table, rows):
            if rows:
                execute_values(c, f"insert into {table} values %s", rows)
        put("dim_zone", [(b["zone_id"],) for b in blocks] + [("LAHAN",)])
        put("dim_crop", [(b["zone_id"], b["crop"], b["area_m2"], b["kc"], b["moisture_min"],
                          b["moisture_max"], b["deficit_threshold_mm"]) for b in blocks])
        put("dim_device", [(d["device_id"], d["device_type"], d["zone_id"]) for d in devices])
        put("dim_time", [(t, t.date(), t.hour) for t in sorted({r[0] for r in hourly})])
        put("fact_zone_hourly", hourly)
        put("fact_irrigation", irrigation)
        put("fact_recommendation", recs)
        put("dq_report", report)
    pg.close()


with DAG("etl_irigasi", start_date=datetime(2026, 1, 1), schedule="*/10 * * * *", catchup=False,
         max_active_runs=1, is_paused_upon_creation=False) as dag:
    PythonOperator(task_id="etl_dq_load", python_callable=etl, retries=2)
