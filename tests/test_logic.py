import json, sys, random
from collections import Counter
from datetime import datetime, timedelta, timezone
sys.path[:0] = ["src/app", "src/airflow/dags"]
from simulator import messages
from logic import clean, water_balance
from devices import DEVICES

random.seed(1)
assert len(DEVICES) == 20
start = datetime(2026, 11, 28, tzinfo=timezone.utc)
payloads, injected = [], Counter()
for s in range(0, 86400, 60):
    for m, d in messages(start + timedelta(seconds=s)):
        payloads.append(json.dumps(m))
        if d: injected[d] += 1
df, caught = clean(payloads)
print("pesan", len(payloads)); print("disisipkan", dict(injected)); print("tertangkap", caught)
assert all(caught[k] == injected[k] for k in injected)

blocks = [{"zone_id": "BLOK-1", "kc": 1.0, "area_m2": 500, "deficit_threshold_mm": 10}]
days = [{"date": (start + timedelta(days=i)).date(), "tmin": 17, "tmax": 32,
         "rain_mm": 3 if i == 5 else 0, "irrigation_l": {}} for i in range(8)]
irr, recs = water_balance(days, blocks)
for r in recs: print(r[:4])
dates = [r[0] for r in recs if r[2] == "IRIGASI"]
assert dates and all((b - a).days >= 2 for a, b in zip(dates, dates[1:]))
assert any(r[2].startswith("DITUNDA") for r in recs)
print("LOLOS")
