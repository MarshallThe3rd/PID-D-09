"""ETL Pandas, data quality, dan neraca air (tanpa dependensi database agar bisa dites)."""
import json, math
from datetime import datetime, timezone
import pandas as pd

PHYS = {"moisture_pct": (0, 100), "soil_temp_c": (-10, 60), "air_temp_c": (-10, 60),
        "humidity_pct": (0, 100), "wind_ms": (0, 60), "rain_mm": (0, 200),
        "solar_wm2": (0, 1500), "flow_lpm": (0, 500)}
LATITUDE = -7.0


def parse_time(ts):
    """Kembalikan (waktu UTC, apakah formatnya tidak standar)."""
    if isinstance(ts, (int, float)):
        return datetime.fromtimestamp(ts, timezone.utc), True
    t = datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(timezone.utc)
    return t, not ts.endswith("Z")


def clean(payloads):
    """Hasil: tabel panjang bersih dan jumlah data kotor per jenis."""
    caught = {"null": 0, "dup": 0, "range": 0, "time": 0, "invalid": 0}
    seen, rows = set(), []
    for p in payloads:
        try:
            m = json.loads(p)
            t, odd = parse_time(m["timestamp"])
            dev, zone, data = m["device_id"], m["zone_id"], m["data"]
        except Exception:
            caught["invalid"] += 1
            continue
        if (dev, t) in seen:                 # duplikat: dibuang
            caught["dup"] += 1
            continue
        seen.add((dev, t))
        caught["time"] += odd                # format waktu: dinormalkan ke UTC
        for k, v in data.items():
            if v is None:                    # null: nilai dibuang
                caught["null"] += 1
            elif k in PHYS and not PHYS[k][0] <= v <= PHYS[k][1]:
                caught["range"] += 1         # mustahil: nilai dibuang
            else:
                rows.append((t.replace(tzinfo=None), dev, zone, k, float(v)))
    return pd.DataFrame(rows, columns=["ts", "device_id", "zone_id", "param", "value"]), caught


def extraterrestrial_mm(day):
    """Radiasi ekstraterestrial (FAO) dalam ekuivalen mm/hari."""
    j, phi = day.timetuple().tm_yday, math.radians(LATITUDE)
    dr = 1 + 0.033 * math.cos(2 * math.pi * j / 365)
    d = 0.409 * math.sin(2 * math.pi * j / 365 - 1.39)
    ws = math.acos(-math.tan(phi) * math.tan(d))
    ra = 24 * 60 / math.pi * 0.0820 * dr * (ws * math.sin(phi) * math.sin(d) + math.cos(phi) * math.cos(d) * math.sin(ws))
    return 0.408 * ra


def hargreaves(tmin, tmax, day):
    return 0.0023 * ((tmin + tmax) / 2 + 17.8) * math.sqrt(max(tmax - tmin, 0)) * extraterrestrial_mm(day)


def water_balance(days, blocks, rain_delay_mm=2.0, cooldown_days=2):
    """days: list dict(date, tmin, tmax, rain_mm, irrigation_l{zone}) urut tanggal."""
    irrigation, recs = [], []
    for z in blocks:
        deficit, last = 0.0, None
        for d in days:
            et = hargreaves(d["tmin"], d["tmax"], d["date"])
            liters = d["irrigation_l"].get(z["zone_id"], 0.0)
            prev = deficit
            deficit = max(0.0, prev + et * z["kc"] - d["rain_mm"] - liters / z["area_m2"])
            irrigation.append((d["date"], z["zone_id"], d["tmin"], d["tmax"], et, d["rain_mm"], liters, prev, deficit))
            if deficit <= z["deficit_threshold_mm"]:
                continue
            if last and (d["date"] - last).days < cooldown_days:
                continue
            why = (f"defisit {deficit:.1f} mm > ambang {z['deficit_threshold_mm']} mm; ET0 {et:.1f} mm, "
                   f"hujan {d['rain_mm']:.1f} mm")
            if d["rain_mm"] >= rain_delay_mm:
                recs.append((d["date"], z["zone_id"], "DITUNDA (hujan)", 0.0, deficit, why))
            else:
                recs.append((d["date"], z["zone_id"], "IRIGASI", round(deficit * z["area_m2"]), deficit, why))
                last = d["date"]
    return irrigation, recs
