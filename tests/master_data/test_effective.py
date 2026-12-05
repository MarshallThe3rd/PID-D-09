import unittest
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from src.master_data import (
    ConfigurationValidationError,
    EffectiveConfigurationRegistry,
    EffectiveVersion,
)

JAKARTA = ZoneInfo("Asia/Jakarta")


def time(day: int, hour: int = 0) -> datetime:
    return datetime(2026, 1, day, hour, tzinfo=JAKARTA)


class EffectiveVersionTests(unittest.TestCase):
    def test_ranges_are_start_inclusive_and_end_exclusive(self) -> None:
        registry = EffectiveConfigurationRegistry(
            (
                EffectiveVersion(
                    "opaque-target", "opaque-version-a", time(1), time(2), "old"
                ),
                EffectiveVersion(
                    "opaque-target", "opaque-version-b", time(2), None, "new"
                ),
            )
        )

        self.assertEqual(registry.at("opaque-target", time(1)).value, "old")
        self.assertEqual(registry.at("opaque-target", time(1, 23)).value, "old")
        self.assertEqual(registry.at("opaque-target", time(2)).value, "new")
        self.assertEqual(registry.at("opaque-target", time(3)).value, "new")
        self.assertIsNone(registry.at("unknown-target", time(2)))

    def test_touching_ranges_are_allowed_but_overlap_is_rejected(self) -> None:
        first = EffectiveVersion(
            "target", "version-a", time(1), time(2), "first"
        )
        second = EffectiveVersion("target", "version-b", time(2), None, "second")
        self.assertEqual(
            len(EffectiveConfigurationRegistry((first, second)).versions_for("target")),
            2,
        )
        overlap = EffectiveVersion(
            "target", "version-c", time(1, 12), time(3), "overlap"
        )
        with self.assertRaisesRegex(ConfigurationValidationError, "overlapping"):
            EffectiveConfigurationRegistry((first, second, overlap))

    def test_open_ended_range_cannot_overlap_a_later_version(self) -> None:
        first = EffectiveVersion("target", "version-a", time(1), None, "first")
        later = EffectiveVersion("target", "version-b", time(2), None, "later")
        with self.assertRaisesRegex(ConfigurationValidationError, "overlapping"):
            EffectiveConfigurationRegistry((first, later))

    def test_invalid_ranges_and_naive_datetimes_are_rejected(self) -> None:
        with self.assertRaisesRegex(ConfigurationValidationError, "earlier"):
            EffectiveVersion("target", "version", time(2), time(2), "value")
        with self.assertRaisesRegex(ConfigurationValidationError, "earlier"):
            EffectiveVersion("target", "version", time(2), time(1), "value")
        with self.assertRaisesRegex(ConfigurationValidationError, "timezone-aware"):
            EffectiveVersion(
                "target", "version", datetime(2026, 1, 1), None, "value"
            )

    def test_duplicate_version_identifiers_are_rejected(self) -> None:
        first = EffectiveVersion("target-a", "same-version", time(1), None, "first")
        second = EffectiveVersion("target-b", "same-version", time(1), None, "second")
        with self.assertRaisesRegex(ConfigurationValidationError, "duplicate version"):
            EffectiveConfigurationRegistry((first, second))

    def test_lookup_rejects_naive_event_time(self) -> None:
        registry = EffectiveConfigurationRegistry(
            (EffectiveVersion("target", "version", time(1), None, "value"),)
        )
        with self.assertRaisesRegex(ConfigurationValidationError, "timezone-aware"):
            registry.at("target", datetime(2026, 1, 1))

    def test_lookup_normalizes_aware_event_time_to_effective_timezone(self) -> None:
        registry = EffectiveConfigurationRegistry(
            (EffectiveVersion("target", "version", time(1), time(2), "value"),)
        )
        event_time_utc = datetime(2025, 12, 31, 17, tzinfo=timezone.utc)
        self.assertEqual(registry.at("target", event_time_utc).value, "value")


if __name__ == "__main__":
    unittest.main()
