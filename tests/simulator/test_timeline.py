import json
import unittest
from datetime import datetime, timedelta, timezone

from src.simulator.timeline import (
    DEFAULT_BLOCK_AREA_M2,
    DEFAULT_CADENCE_SECONDS,
    DEFAULT_DEVICE_COUNT,
    DEFAULT_END,
    DEFAULT_SEED,
    DEFAULT_START,
    SOIL_SENSOR_COUNT,
    VALVE_COUNT,
    WEATHER_STATION_COUNT,
    count_default_event_slots,
    count_event_slots,
    count_event_slots_for_device_count,
    iter_device_event_times,
)


class EventTimeGridTests(unittest.TestCase):
    def test_interval_end_timestamps_are_cadence_aligned_and_device_ordered(self):
        start = datetime(2026, 11, 27, tzinfo=timezone.utc)
        end = start + timedelta(seconds=2)

        slots = list(iter_device_event_times(("device-b", "device-a"), start, end))

        self.assertEqual(
            slots,
            [
                ("device-a", start + timedelta(seconds=1)),
                ("device-b", start + timedelta(seconds=1)),
                ("device-a", end),
                ("device-b", end),
            ],
        )

    def test_repeated_schedule_has_identical_serialized_timestamp_sequence(self):
        start = datetime(2026, 11, 27, tzinfo=timezone.utc)
        end = start + timedelta(seconds=3)

        def serialize_schedule():
            return json.dumps(
                [
                    {
                        "device_id": device_id,
                        "timestamp": event_time.isoformat().replace("+00:00", "Z"),
                    }
                    for device_id, event_time in iter_device_event_times(
                        ("device-b", "device-a"), start, end
                    )
                ],
                sort_keys=True,
                separators=(",", ":"),
            )

        self.assertEqual(serialize_schedule(), serialize_schedule())

    def test_local_aware_bounds_are_normalized_to_utc(self):
        start = datetime.fromisoformat("2026-11-27T00:00:00+07:00")
        end = datetime.fromisoformat("2026-11-27T00:00:02+07:00")

        slots = list(iter_device_event_times(("device-a",), start, end))

        self.assertEqual(
            slots[0][1],
            datetime(2026, 11, 26, 17, 0, 1, tzinfo=timezone.utc),
        )
        self.assertEqual(
            slots[-1][1],
            datetime(2026, 11, 26, 17, 0, 2, tzinfo=timezone.utc),
        )

    def test_slot_count_matches_grid_for_non_aligned_end(self):
        start = datetime(2026, 11, 27, tzinfo=timezone.utc)
        end = start + timedelta(milliseconds=2500)

        slots = list(iter_device_event_times(("device-a",), start, end))

        self.assertEqual(count_event_slots(("device-a",), start, end), len(slots))
        self.assertEqual(
            [event_time for _, event_time in slots],
            [start + timedelta(seconds=1), start + timedelta(seconds=2)],
        )
        self.assertEqual(len(slots), 2)

    def test_default_period_count_does_not_materialize_records(self):
        self.assertEqual(
            count_event_slots_for_device_count(
                DEFAULT_DEVICE_COUNT, DEFAULT_START, DEFAULT_END
            ),
            12_096_000,
        )
        self.assertEqual(count_default_event_slots(), 12_096_000)

    def test_count_by_device_count_does_not_require_device_identities(self):
        start = datetime(2026, 11, 27, tzinfo=timezone.utc)
        end = start + timedelta(seconds=3)

        self.assertEqual(count_event_slots_for_device_count(20, start, end), 60)

    def test_count_by_device_count_rejects_invalid_counts(self):
        start = datetime(2026, 11, 27, tzinfo=timezone.utc)
        end = start + timedelta(seconds=1)

        with self.assertRaisesRegex(ValueError, "negative"):
            count_event_slots_for_device_count(-1, start, end)

        with self.assertRaisesRegex(TypeError, "integer"):
            count_event_slots_for_device_count(True, start, end)

    def test_default_configuration_matches_approved_simulation_scale(self):
        self.assertEqual(
            (SOIL_SENSOR_COUNT, WEATHER_STATION_COUNT, VALVE_COUNT),
            (12, 2, 6),
        )
        self.assertEqual(DEFAULT_DEVICE_COUNT, 20)
        self.assertEqual(DEFAULT_CADENCE_SECONDS, 1)
        self.assertEqual(DEFAULT_SEED, 42)
        self.assertEqual(DEFAULT_BLOCK_AREA_M2, 10.0)

    def test_default_range_includes_first_slot_and_excludes_end(self):
        slots = iter_device_event_times(("fixture-device",), DEFAULT_START, DEFAULT_END)
        first = next(slots)
        last = None
        for last in slots:
            pass

        self.assertEqual(
            first[1].astimezone(DEFAULT_START.tzinfo),
            datetime.fromisoformat("2026-11-27T00:00:01+07:00"),
        )
        self.assertEqual(
            last[1].astimezone(DEFAULT_START.tzinfo),
            datetime.fromisoformat("2026-12-04T00:00:00+07:00"),
        )
        self.assertEqual(
            count_event_slots(("fixture-device",), DEFAULT_START, DEFAULT_END),
            604_800,
        )
        self.assertEqual(count_default_event_slots(), 12_096_000)

    def test_local_day_range_has_exactly_one_day_of_slots(self):
        day_start = datetime.fromisoformat("2026-11-27T00:00:00+07:00")
        next_day = datetime.fromisoformat("2026-11-28T00:00:00+07:00")
        slots = list(iter_device_event_times(("fixture-device",), day_start, next_day))

        self.assertEqual(len(slots), 86_400)
        self.assertEqual(
            slots[0][1].astimezone(day_start.tzinfo),
            datetime.fromisoformat("2026-11-27T00:00:01+07:00"),
        )
        self.assertEqual(
            slots[-1][1].astimezone(day_start.tzinfo),
            datetime.fromisoformat("2026-11-28T00:00:00+07:00"),
        )

    def test_rejects_naive_bounds_and_duplicate_device_keys(self):
        start = datetime(2026, 11, 27)
        end = start + timedelta(seconds=1)

        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            list(iter_device_event_times(("device-a",), start, end))

        with self.assertRaisesRegex(ValueError, "unique"):
            list(
                iter_device_event_times(
                    ("device-a", "device-a"),
                    start.replace(tzinfo=timezone.utc),
                    end.replace(tzinfo=timezone.utc),
                )
            )

    def test_rejects_empty_identifiers_invalid_cadence_and_reversed_bounds(self):
        start = datetime(2026, 11, 27, tzinfo=timezone.utc)
        end = start + timedelta(seconds=1)

        with self.assertRaisesRegex(ValueError, "non-empty"):
            list(iter_device_event_times(("",), start, end))

        with self.assertRaisesRegex(ValueError, "positive"):
            list(iter_device_event_times(("device-a",), start, end, 0))

        with self.assertRaisesRegex(ValueError, "earlier"):
            list(iter_device_event_times(("device-a",), end, start))


if __name__ == "__main__":
    unittest.main()
