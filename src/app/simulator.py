import json, math, os, random, sys, time
from collections import Counter
from datetime import datetime, timedelta, timezone

from devices import DEVICES

RATES = {k: float(os.getenv("DIRTY_" + k.upper(), d))
         for k, d in (("null", .02), ("dup", .02), ("range", .02), ("time", .05))}
BAD = {"moisture_pct": 120, "soil_temp_c": 90, "air_temp_c": 85, "humidity_pct": 150,
       "wind_ms": -5, "rain_mm": -1, "solar_wm2": 5000, "flow_lpm": -10}


def reading(kind, zone, t):
    """Pola harian. rain_mm = intensitas (mm/jam)."""
    h = (t.hour + t.minute / 60 + 7) % 24                      # jam WIB
    sun = max(0.0, math.sin((h - 6) / 12 * math.pi))
    local = t + timedelta(hours=7)
    rain = local.toordinal() % 4 == 0 and 14 <= h < 16
    # irigasi 30 menit tiap 3 hari, bergiliran antar blok
    block = int(zone[-1]) if zone.startswith("BLOK") else 0
    irrigating = (local.toordinal() + block) % 3 == 0 and 6 <= h < 6.5
    if kind == "weather":
        temp = 24 + 8 * math.sin((h - 8) / 24 * 2 * math.pi) + random.gauss(0, .4)
        return {"air_temp_c": round(temp, 2), "humidity_pct": round(75 - 20 * sun + random.gauss(0, 2), 2),
                "wind_ms": round(abs(random.gauss(2, .7)), 2),
                "rain_mm": round(random.uniform(4, 8), 2) if rain else 0.0,
                "solar_wm2": round((300 if rain else 900) * sun, 1)}
    if kind == "valve":
        return {"valve_open": irrigating, "flow_lpm": round(random.uniform(55, 65), 2) if irrigating else 0.0}
    # kelembaban turun bertahap, naik setelah irigasi (jam 06) atau hujan (jam 14)
    since_irr = ((local.toordinal() + block) % 3) * 24 + h - 6
    if since_irr < 0:
        since_irr += 72
    since_rain = (local.toordinal() % 4) * 24 + h - 14
    if since_rain < 0:
        since_rain += 96
    moisture = 11 + block + max(14 * math.exp(-since_irr / 40), 12 * math.exp(-since_rain / 40))
    return {"moisture_pct": round(moisture + random.gauss(0, .5), 2),
            "soil_temp_c": round(25 + 3 * sun + random.gauss(0, .3), 2)}


def messages(t):
    """Hasilkan (payload, jenis_kotor) untuk semua perangkat pada waktu t."""
    for dev, kind, zone in DEVICES:
        msg = {"device_id": dev, "device_type": kind, "zone_id": zone,
               "timestamp": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "data": reading(kind, zone, t)}
        r, acc, dirty = random.random(), 0.0, None
        for name, p in RATES.items():
            acc += p
            if r < acc:
                dirty = name
                break
        numeric = [k for k in msg["data"] if k in BAD]
        if dirty == "null":
            msg["data"][random.choice(numeric)] = None
        elif dirty == "range":
            k = random.choice(numeric)
            msg["data"][k] = BAD[k]
        elif dirty == "time":
            msg["timestamp"] = (int(t.timestamp()) if random.random() < .5
                                else t.astimezone(timezone(timedelta(hours=7))).isoformat(timespec="seconds"))
        yield msg, dirty
        if dirty == "dup":
            yield msg, None


def mongo():
    from pymongo import MongoClient
    return MongoClient("mongodb://mongo:27017").pid


def count(db, day, c):
    if c:
        db.dq_injected.update_one({"_id": day}, {"$inc": dict(c)}, upsert=True)


def backfill(db, days=7, step=60):
    if db.meta.find_one({"_id": "backfill"}):
        return print("backfill sudah ada")
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    for d in range(days, 0, -1):
        start = today - timedelta(days=d)
        day = start.strftime("%Y-%m-%d")
        db.raw.delete_many({"day": day, "source": "backfill"})
        docs, c = [], Counter()
        for s in range(0, 86400, step):
            for msg, dirty in messages(start + timedelta(seconds=s)):
                docs.append({"day": day, "source": "backfill", "payload": json.dumps(msg)})
                if dirty:
                    c[dirty] += 1
        db.raw.insert_many(docs)
        db.dq_injected.update_one({"_id": day}, {"$set": dict(c)}, upsert=True)
        print(day, len(docs), dict(c))
    db.meta.insert_one({"_id": "backfill"})


def live(db):
    import paho.mqtt.client as mqtt
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    while True:
        try:
            client.connect("mosquitto", 1883)
            break
        except OSError:
            time.sleep(2)
    client.loop_start()
    while True:
        t0 = time.time()
        now = datetime.now(timezone.utc)
        c = Counter()
        for msg, dirty in messages(now):
            client.publish(f"farm/{msg['zone_id']}/{msg['device_id']}", json.dumps(msg), qos=1)
            if dirty:
                c[dirty] += 1
        count(db, now.strftime("%Y-%m-%d"), c)
        time.sleep(max(0, 1 - (time.time() - t0)))


if __name__ == "__main__":
    db = mongo()
    db.raw.create_index("day")
    backfill(db) if sys.argv[1] == "backfill" else live(db)
