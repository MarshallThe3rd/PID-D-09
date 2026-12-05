"""Event-time slots for bounded simulator runs."""

from collections.abc import Iterable, Iterator
from datetime import datetime, timedelta, timezone

DEFAULT_START = datetime.fromisoformat("2026-11-27T00:00:00+07:00")
DEFAULT_END = datetime.fromisoformat("2026-12-04T00:00:00+07:00")
DEFAULT_CADENCE_SECONDS = 1
DEFAULT_SEED = 42
SOIL_SENSOR_COUNT = 12
WEATHER_STATION_COUNT = 2
VALVE_COUNT = 6
DEFAULT_DEVICE_COUNT = SOIL_SENSOR_COUNT + WEATHER_STATION_COUNT + VALVE_COUNT
DEFAULT_BLOCK_AREA_M2 = 10.0


def _prepare_grid(
    device_ids: Iterable[str],
    start: datetime,
    end: datetime,
    cadence_seconds: int,
) -> tuple[tuple[str, ...], datetime, datetime, int]:
    start_utc, end_utc, cadence = _prepare_range(start, end, cadence_seconds)

    devices = tuple(device_ids)
    if any(not isinstance(device_id, str) or not device_id for device_id in devices):
        raise ValueError("device identifiers must be non-empty strings")
    if len(set(devices)) != len(devices):
        raise ValueError("device identifiers must be unique")

    return tuple(sorted(devices)), start_utc, end_utc, cadence


def _prepare_range(
    start: datetime,
    end: datetime,
    cadence_seconds: int,
) -> tuple[datetime, datetime, int]:
    if not isinstance(start, datetime) or not isinstance(end, datetime):
        raise TypeError("start and end must be datetime values")
    if start.utcoffset() is None or end.utcoffset() is None:
        raise ValueError("start and end must be timezone-aware")
    if isinstance(cadence_seconds, bool) or not isinstance(cadence_seconds, int):
        raise TypeError("cadence_seconds must be an integer")
    if cadence_seconds <= 0:
        raise ValueError("cadence_seconds must be positive")

    start_utc = start.astimezone(timezone.utc)
    end_utc = end.astimezone(timezone.utc)
    if start_utc >= end_utc:
        raise ValueError("start must be earlier than end")

    return start_utc, end_utc, cadence_seconds


def _count_time_slots(
    start_utc: datetime,
    end_utc: datetime,
    cadence_seconds: int,
) -> int:
    duration = end_utc - start_utc
    duration_microseconds = (
        duration.days * 86_400_000_000
        + duration.seconds * 1_000_000
        + duration.microseconds
    )
    cadence_microseconds = cadence_seconds * 1_000_000
    return (
        duration_microseconds + cadence_microseconds - 1
    ) // cadence_microseconds


def iter_device_event_times(
    device_ids: Iterable[str],
    start: datetime,
    end: datetime,
    cadence_seconds: int = 1,
) -> Iterator[tuple[str, datetime]]:
    """Yield deterministic device/time slots in the half-open UTC range.

    This schedules event timestamps only; it does not define the measurement
    interval represented by a timestamp or a telemetry message schema.
    """
    devices, start_utc, end_utc, cadence = _prepare_grid(
        device_ids, start, end, cadence_seconds
    )
    event_time = start_utc
    step = timedelta(seconds=cadence)
    while event_time < end_utc:
        for device_id in devices:
            yield device_id, event_time
        event_time += step


def count_event_slots(
    device_ids: Iterable[str],
    start: datetime,
    end: datetime,
    cadence_seconds: int = 1,
) -> int:
    """Count scheduled slots without materializing the event-time grid."""
    devices, start_utc, end_utc, cadence = _prepare_grid(
        device_ids, start, end, cadence_seconds
    )
    return len(devices) * _count_time_slots(start_utc, end_utc, cadence)


def count_event_slots_for_device_count(
    device_count: int,
    start: datetime,
    end: datetime,
    cadence_seconds: int = DEFAULT_CADENCE_SECONDS,
) -> int:
    """Count timeline slots by device count without inventing device identities."""
    if isinstance(device_count, bool) or not isinstance(device_count, int):
        raise TypeError("device_count must be an integer")
    if device_count < 0:
        raise ValueError("device_count must not be negative")

    start_utc, end_utc, cadence = _prepare_range(start, end, cadence_seconds)
    return device_count * _count_time_slots(start_utc, end_utc, cadence)


def count_default_event_slots() -> int:
    """Count the SPEC default logical event slots without allocating records."""
    return count_event_slots_for_device_count(
        DEFAULT_DEVICE_COUNT,
        DEFAULT_START,
        DEFAULT_END,
        DEFAULT_CADENCE_SECONDS,
    )
