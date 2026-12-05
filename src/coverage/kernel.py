"""Pure, dependency-free coverage kernel; this is not integrated with Spark."""

from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum
import math
from numbers import Real
from typing import Optional, Tuple


DEFAULT_COVERAGE_THRESHOLD = 0.90


class DeviceMeasurementStatus(str, Enum):
    QUALIFIED = "QUALIFIED"
    INSUFFICIENT_COVERAGE = "INSUFFICIENT_COVERAGE"


class ZoneSoilStatus(str, Enum):
    BOTH_SENSORS = "BOTH_SENSORS"
    REDUCED_CONFIDENCE = "REDUCED_CONFIDENCE"
    INSUFFICIENT_COVERAGE = "INSUFFICIENT_COVERAGE"


class ZoneConfidence(str, Enum):
    NORMAL = "NORMAL"
    REDUCED = "REDUCED"
    NONE = "NONE"


@dataclass(frozen=True)
class DeviceMeasurementCoverage:
    device_id: str
    measurement: str
    expected_count: int
    valid_count: int
    coverage_fraction: float
    threshold: float
    status: DeviceMeasurementStatus


@dataclass(frozen=True)
class SensorMeasurement:
    device_id: str
    value: Optional[float]
    valid_count: int
    expected_count: int


@dataclass(frozen=True)
class ZoneSoilAggregate:
    zone_id: str
    measurement: str
    value: Optional[float]
    status: ZoneSoilStatus
    confidence: ZoneConfidence
    contributing_device_ids: Tuple[str, ...]
    sensor_statuses: Tuple[DeviceMeasurementCoverage, ...]


def evaluate_device_measurement(
    device_id: str,
    measurement: str,
    valid_count: int,
    expected_count: int,
    threshold: float = DEFAULT_COVERAGE_THRESHOLD,
) -> DeviceMeasurementCoverage:
    """Evaluate one device/measurement independently against its own coverage."""
    _validate_identifier("device_id", device_id)
    _validate_identifier("measurement", measurement)
    _validate_counts(valid_count, expected_count)
    threshold = _validate_threshold(threshold)

    coverage_fraction = valid_count / expected_count
    status = (
        DeviceMeasurementStatus.QUALIFIED
        if coverage_fraction >= threshold
        else DeviceMeasurementStatus.INSUFFICIENT_COVERAGE
    )
    return DeviceMeasurementCoverage(
        device_id=device_id,
        measurement=measurement,
        expected_count=expected_count,
        valid_count=valid_count,
        coverage_fraction=coverage_fraction,
        threshold=threshold,
        status=status,
    )


def aggregate_zone_soil(
    zone_id: str,
    measurement: str,
    sensor_measurements: Sequence[SensorMeasurement],
    threshold: float = DEFAULT_COVERAGE_THRESHOLD,
) -> ZoneSoilAggregate:
    """Aggregate exactly two assigned sensors without substituting missing values.

    A sensor contributes only when its per-device coverage qualifies and it has
    a finite measurement value. A missing value is never interpreted as zero.
    """
    _validate_identifier("zone_id", zone_id)
    _validate_identifier("measurement", measurement)
    threshold = _validate_threshold(threshold)
    if (
        not isinstance(sensor_measurements, Sequence)
        or len(sensor_measurements) != 2
    ):
        raise ValueError("sensor_measurements must contain exactly two sensors")

    if any(
        not isinstance(sensor, SensorMeasurement)
        for sensor in sensor_measurements
    ):
        raise ValueError("each entry must be a SensorMeasurement")
    for sensor in sensor_measurements:
        _validate_identifier("device_id", sensor.device_id)
    sensor_ids = tuple(sensor.device_id for sensor in sensor_measurements)
    if len(set(sensor_ids)) != 2:
        raise ValueError("sensor device_id values must be distinct")

    statuses = []
    contributors = []
    for sensor in sensor_measurements:
        value = _validate_value(sensor.value)
        coverage = evaluate_device_measurement(
            sensor.device_id,
            measurement,
            sensor.valid_count,
            sensor.expected_count,
            threshold,
        )
        statuses.append(coverage)
        if (
            coverage.status is DeviceMeasurementStatus.QUALIFIED
            and value is not None
        ):
            contributors.append((sensor.device_id, value))

    if len(contributors) == 2:
        status = ZoneSoilStatus.BOTH_SENSORS
        confidence = ZoneConfidence.NORMAL
        value = (contributors[0][1] + contributors[1][1]) / 2
    elif len(contributors) == 1:
        status = ZoneSoilStatus.REDUCED_CONFIDENCE
        confidence = ZoneConfidence.REDUCED
        value = contributors[0][1]
    else:
        status = ZoneSoilStatus.INSUFFICIENT_COVERAGE
        confidence = ZoneConfidence.NONE
        value = None

    return ZoneSoilAggregate(
        zone_id=zone_id,
        measurement=measurement,
        value=value,
        status=status,
        confidence=confidence,
        contributing_device_ids=tuple(device_id for device_id, _ in contributors),
        sensor_statuses=tuple(statuses),
    )


def _validate_identifier(name: str, value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")


def _validate_counts(valid_count: int, expected_count: int) -> None:
    if type(expected_count) is not int or expected_count <= 0:
        raise ValueError("expected_count must be a positive integer")
    if type(valid_count) is not int or not 0 <= valid_count <= expected_count:
        raise ValueError("valid_count must be an integer from 0 to expected_count")


def _validate_threshold(threshold: Real) -> float:
    if isinstance(threshold, bool) or not isinstance(threshold, Real):
        raise ValueError("threshold must be a finite number in (0, 1]")
    try:
        threshold = float(threshold)
    except OverflowError as error:
        raise ValueError("threshold must be a finite number in (0, 1]") from error
    if not math.isfinite(threshold) or not 0 < threshold <= 1:
        raise ValueError("threshold must be a finite number in (0, 1]")
    return threshold


def _validate_value(value: Optional[float]) -> Optional[float]:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError("measurement value must be finite or None")
    try:
        value = float(value)
    except OverflowError as error:
        raise ValueError("measurement value must be finite or None") from error
    if not math.isfinite(value):
        raise ValueError("measurement value must be finite or None")
    return value
