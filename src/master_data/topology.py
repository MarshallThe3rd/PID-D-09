"""In-memory validation of the approved six-zone device relationships."""

from collections import Counter
from dataclasses import dataclass
from enum import Enum

from .models import ConfigurationValidationError


class TopologyValidationError(ConfigurationValidationError):
    """Raised when device counts or assignments differ from the SPEC."""


class DeviceType(str, Enum):
    SOIL_SENSOR = "soil_sensor"
    WEATHER_STATION = "weather_station"
    IRRIGATION_VALVE = "irrigation_valve"


def _require_opaque_id(name: str, value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise TopologyValidationError(f"{name} must be a non-empty opaque identifier")


@dataclass(frozen=True, slots=True)
class Zone:
    zone_id: str
    number: int

    def __post_init__(self) -> None:
        _require_opaque_id("zone_id", self.zone_id)
        if isinstance(self.number, bool) or not isinstance(self.number, int):
            raise TopologyValidationError("zone number must be an integer")


@dataclass(frozen=True, slots=True)
class Device:
    device_id: str
    device_type: DeviceType
    zone_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        _require_opaque_id("device_id", self.device_id)
        if not isinstance(self.device_type, DeviceType):
            raise TopologyValidationError("device_type must be a supported DeviceType")
        if len(set(self.zone_ids)) != len(self.zone_ids):
            raise TopologyValidationError(
                f"device {self.device_id!r} has a duplicate zone assignment"
            )
        for zone_id in self.zone_ids:
            _require_opaque_id("assigned zone_id", zone_id)


@dataclass(frozen=True, slots=True)
class Topology:
    zones: tuple[Zone, ...]
    devices: tuple[Device, ...]

    def __post_init__(self) -> None:
        _validate_topology(self.zones, self.devices)


def _validate_topology(zones: tuple[Zone, ...], devices: tuple[Device, ...]) -> None:
    zone_ids = [zone.zone_id for zone in zones]
    if len(zone_ids) != len(set(zone_ids)):
        raise TopologyValidationError("zone identifiers must be unique")
    if sorted(zone.number for zone in zones) != [1, 2, 3, 4, 5, 6]:
        raise TopologyValidationError(
            "topology must contain zones numbered 1 through 6"
        )

    device_ids = [device.device_id for device in devices]
    if len(device_ids) != len(set(device_ids)):
        raise TopologyValidationError("device identifiers must be unique")

    zone_number_by_id = {zone.zone_id: zone.number for zone in zones}
    known_zone_ids = set(zone_ids)
    soil_sensor_counts: Counter[str] = Counter()
    valve_counts: Counter[str] = Counter()
    weather_groups: list[frozenset[int]] = []
    device_type_counts: Counter[DeviceType] = Counter()

    for device in devices:
        device_type_counts[device.device_type] += 1
        if not set(device.zone_ids) <= known_zone_ids:
            raise TopologyValidationError(
                f"device {device.device_id!r} references an unknown zone"
            )
        if device.device_type in (DeviceType.SOIL_SENSOR, DeviceType.IRRIGATION_VALVE):
            if len(device.zone_ids) != 1:
                raise TopologyValidationError(
                    f"{device.device_type.value} must be assigned to exactly one zone"
                )
            zone_id = device.zone_ids[0]
            if device.device_type is DeviceType.SOIL_SENSOR:
                soil_sensor_counts[zone_id] += 1
            else:
                valve_counts[zone_id] += 1
        else:
            if len(device.zone_ids) != 3:
                raise TopologyValidationError(
                    "weather station must serve exactly three zones"
                )
            weather_groups.append(
                frozenset(zone_number_by_id[zone_id] for zone_id in device.zone_ids)
            )

    if device_type_counts != Counter(
        {
            DeviceType.SOIL_SENSOR: 12,
            DeviceType.WEATHER_STATION: 2,
            DeviceType.IRRIGATION_VALVE: 6,
        }
    ):
        raise TopologyValidationError(
            "topology must contain 12 soil sensors, 2 weather stations, and 6 valves"
        )

    for zone in zones:
        if soil_sensor_counts[zone.zone_id] != 2:
            raise TopologyValidationError(
                f"zone {zone.number} must have exactly two soil sensors"
            )
        if valve_counts[zone.zone_id] != 1:
            raise TopologyValidationError(
                f"zone {zone.number} must have exactly one valve"
            )

    expected_weather_groups = {frozenset({1, 2, 3}), frozenset({4, 5, 6})}
    if len(weather_groups) != 2 or set(weather_groups) != expected_weather_groups:
        raise TopologyValidationError(
            "weather stations must serve zones 1–3 and zones 4–6, "
            "one station per group"
        )
