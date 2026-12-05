"""Temporary seeded measurement sampling within SPEC normal ranges."""

import math
from random import Random
from typing import Literal


DeviceType = Literal["soil_sensor", "weather_station", "irrigation_valve"]

DEFAULT_INTERVAL_DURATION_SECONDS = 1.0
DEFAULT_RAINFALL_INTENSITY_MM_PER_HOUR = 300.0
DEFAULT_NOMINAL_FLOW_LPM = 10.0
DEFAULT_FLOW_VARIATION_FRACTION = 0.10
MAX_NORMAL_FLOW_LPM = 20.0


def sample_measurements(
    device_type: DeviceType,
    rng: Random,
    *,
    interval_duration_seconds: float = DEFAULT_INTERVAL_DURATION_SECONDS,
    valve_open: bool = False,
    rainfall_intensity_mm_per_hour: float = (
        DEFAULT_RAINFALL_INTENSITY_MM_PER_HOUR
    ),
    nominal_flow_lpm: float = DEFAULT_NOMINAL_FLOW_LPM,
    flow_variation_fraction: float = DEFAULT_FLOW_VARIATION_FRACTION,
) -> dict[str, float | bool]:
    """Return one measurement-only sample; IDs, times, and payloads are omitted."""
    if device_type not in (
        "soil_sensor",
        "weather_station",
        "irrigation_valve",
    ):
        raise ValueError(f"unsupported device_type: {device_type!r}")
    if not isinstance(rng, Random):
        raise TypeError("rng must be a random.Random instance")
    if not isinstance(valve_open, bool):
        raise ValueError("valve_open must be a boolean")

    interval = _finite_number(
        "interval_duration_seconds", interval_duration_seconds
    )
    intensity = _finite_number(
        "rainfall_intensity_mm_per_hour", rainfall_intensity_mm_per_hour
    )
    nominal_flow = _finite_number("nominal_flow_lpm", nominal_flow_lpm)
    variation = _finite_number("flow_variation_fraction", flow_variation_fraction)
    if interval <= 0:
        raise ValueError("interval_duration_seconds must be positive")
    if intensity < 0:
        raise ValueError("rainfall_intensity_mm_per_hour must not be negative")
    if nominal_flow < 0 or variation < 0:
        raise ValueError("nominal flow and variation must not be negative")

    if device_type != "irrigation_valve" and valve_open:
        raise ValueError("valve_open is only valid for irrigation_valve")
    if device_type == "irrigation_valve":
        flow_min = nominal_flow * (1 - variation)
        flow_max = nominal_flow * (1 + variation)
        if flow_min < 0 or flow_max > MAX_NORMAL_FLOW_LPM:
            raise ValueError(
                "configured normal flow variation must remain within 0-20 L/min"
            )
        flow = rng.uniform(flow_min, flow_max) if valve_open else 0.0
        return {"valve_open": valve_open, "flow_lpm": flow}

    if device_type == "soil_sensor":
        return {
            "moisture_pct": rng.uniform(15.0, 45.0),
            "soil_temp_c": rng.uniform(18.0, 40.0),
        }

    rainfall_max = intensity * interval / 3600
    return {
        "air_temp_c": rng.uniform(20.0, 38.0),
        "humidity_pct": rng.uniform(40.0, 95.0),
        "wind_ms": rng.uniform(0.0, 10.0),
        "rain_mm": rng.uniform(0.0, rainfall_max),
        "solar_wm2": rng.uniform(0.0, 1100.0),
    }


def _finite_number(name: str, value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite number")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{name} must be a finite number")
    return result
