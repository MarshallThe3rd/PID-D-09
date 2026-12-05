import unittest

from src.master_data import (
    Device,
    DeviceType,
    Topology,
    TopologyValidationError,
    Zone,
)


def valid_topology() -> Topology:
    zone_ids = ("alder", "basil", "cedar", "dahlia", "elm", "fig")
    zones = tuple(Zone(zone_id, number) for number, zone_id in enumerate(zone_ids, 1))
    soil_ids = (
        "garnet",
        "harbor",
        "indigo",
        "juniper",
        "kestrel",
        "lilac",
        "marble",
        "nectar",
        "opal",
        "pollen",
        "quartz",
        "ripple",
    )
    valve_ids = ("saffron", "thistle", "umber", "velvet", "willow", "xenon")
    devices = [
        Device(device_id, DeviceType.SOIL_SENSOR, (zone_ids[index // 2],))
        for index, device_id in enumerate(soil_ids)
    ]
    devices.extend(
        Device(device_id, DeviceType.IRRIGATION_VALVE, (zone_ids[index],))
        for index, device_id in enumerate(valve_ids)
    )
    devices.extend(
        (
            Device("yarrow", DeviceType.WEATHER_STATION, zone_ids[:3]),
            Device("zephyr", DeviceType.WEATHER_STATION, zone_ids[3:]),
        )
    )
    return Topology(zones, tuple(devices))


class TopologyTests(unittest.TestCase):
    def test_opaque_fixture_ids_can_represent_approved_topology(self) -> None:
        topology = valid_topology()
        self.assertEqual(len(topology.zones), 6)
        self.assertEqual(len(topology.devices), 20)
        self.assertEqual(topology.zones[0].zone_id, "alder")

    def test_duplicate_device_identifier_is_rejected(self) -> None:
        topology = valid_topology()
        devices = list(topology.devices)
        devices[1] = Device(
            devices[0].device_id, devices[1].device_type, devices[1].zone_ids
        )
        with self.assertRaisesRegex(TopologyValidationError, "device identifiers"):
            Topology(topology.zones, tuple(devices))

    def test_incomplete_sensor_assignment_is_rejected(self) -> None:
        topology = valid_topology()
        devices = tuple(
            device
            for device in topology.devices
            if device.device_id != "garnet"
        )
        with self.assertRaisesRegex(TopologyValidationError, "12 soil sensors"):
            Topology(topology.zones, devices)

    def test_wrong_weather_station_group_is_rejected(self) -> None:
        topology = valid_topology()
        devices = list(topology.devices)
        devices[-1] = Device(
            "zephyr", DeviceType.WEATHER_STATION, ("alder", "elm", "fig")
        )
        with self.assertRaisesRegex(TopologyValidationError, "weather stations"):
            Topology(topology.zones, tuple(devices))

    def test_unknown_zone_reference_is_rejected(self) -> None:
        topology = valid_topology()
        devices = list(topology.devices)
        devices[0] = Device("garnet", DeviceType.SOIL_SENSOR, ("unlisted",))
        with self.assertRaisesRegex(TopologyValidationError, "unknown zone"):
            Topology(topology.zones, tuple(devices))


if __name__ == "__main__":
    unittest.main()
