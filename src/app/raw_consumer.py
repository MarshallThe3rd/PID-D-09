import json
from datetime import datetime, timezone
from kafka import KafkaConsumer
from pymongo import MongoClient

db = MongoClient("mongodb://mongo:27017").pid
consumer = KafkaConsumer("farm.telemetry", bootstrap_servers="kafka:9092",
                         group_id="raw-mongo", auto_offset_reset="earliest")


def day_of(payload):
    try:
        ts = json.loads(payload)["timestamp"]
        t = (datetime.fromtimestamp(ts, timezone.utc) if isinstance(ts, (int, float))
             else datetime.fromisoformat(ts.replace("Z", "+00:00")))
        return t.astimezone(timezone.utc).strftime("%Y-%m-%d")
    except Exception:
        return "invalid"


for m in consumer:
    p = m.value.decode(errors="replace")
    db.raw.insert_one({"day": day_of(p), "source": "live", "payload": p,
                       "received_at": datetime.now(timezone.utc)})
