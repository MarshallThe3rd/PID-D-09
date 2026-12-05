import os
import psycopg2
from psycopg2.extras import execute_values
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("irigasi").getOrCreate()
spark.sparkContext.setLogLevel("WARN")

raw = (spark.readStream.format("kafka").option("kafka.bootstrap.servers", "kafka:9092")
       .option("subscribe", "farm.telemetry").option("failOnDataLoss", "false").load()
       .selectExpr("cast(value as string) v"))

ts_raw = F.get_json_object("v", "$.timestamp")
parsed = raw.select(
    F.get_json_object("v", "$.device_id").alias("device_id"),
    F.get_json_object("v", "$.zone_id").alias("zone_id"),
    F.when(ts_raw.rlike("^[0-9]+$"), F.timestamp_seconds(ts_raw.cast("long")))
     .otherwise(F.to_timestamp(ts_raw)).alias("ts"),
    F.from_json(F.get_json_object("v", "$.data"), "map<string,string>").alias("data"))

# batas fisik dan batas tanaman (alert)
PHYS = {"moisture_pct": (0, 100), "soil_temp_c": (-10, 60), "air_temp_c": (-10, 60),
        "humidity_pct": (0, 100), "wind_ms": (0, 60), "rain_mm": (0, 200),
        "solar_wm2": (0, 1500), "flow_lpm": (0, 500)}

long = (parsed.where("ts is not null").withWatermark("ts", "10 minutes")
        .dropDuplicatesWithinWatermark(["device_id", "ts"])
        .select("device_id", "zone_id", "ts", F.explode("data").alias("param", "s"))
        .withColumn("value", F.col("s").cast("double"))
        .where("value is not null"))
cond = F.lit(False)
for p, (lo, hi) in PHYS.items():
    cond = cond | ((F.col("param") == p) & F.col("value").between(lo, hi))
clean = long.where(cond)


def save(sql, rows):
    if not rows:
        return
    con = psycopg2.connect(host="warehouse", dbname="dw", user="postgres", password=os.environ["DB_PASSWORD"])
    with con, con.cursor() as cur:
        execute_values(cur, sql, rows)
    con.close()


def agg(minutes):
    def write(df, _):
        save("insert into rt_agg values %s on conflict (window_min,window_start,zone_id,param) "
             "do update set avg_value=excluded.avg_value", [tuple(r) for r in df.collect()])
    (clean.groupBy(F.window("ts", f"{minutes} minutes"), "zone_id", "param").agg(F.avg("value").alias("a"))
     .select(F.lit(minutes), F.col("window.start"), "zone_id", "param", "a")
     .writeStream.outputMode("update").trigger(processingTime="15 seconds")
     .option("checkpointLocation", f"/tmp/ck/agg{minutes}").foreachBatch(write).start())


def alerts(df, _):
    # batas per tanaman dari dim_crop (asalnya master data MySQL, dimuat DAG)
    # satu alert per perangkat+parameter per 15 menit (cooldown lewat primary key)
    save("insert into rt_alert select v.* from (values %s) as v(bucket,device_id,param,zone_id,ts,value) "
         "join dim_crop c on c.zone_id = v.zone_id "
         "where v.value < c.moisture_min or v.value > c.moisture_max on conflict do nothing",
         [tuple(r) for r in df.collect()])


agg(5)
agg(30)
(clean.where("param='moisture_pct'")
 .select(F.window("ts", "15 minutes").start.alias("bucket"), "device_id", "param", "zone_id", "ts", "value")
 .writeStream.trigger(processingTime="15 seconds").option("checkpointLocation", "/tmp/ck/alert")
 .foreachBatch(alerts).start())
spark.streams.awaitAnyTermination()
