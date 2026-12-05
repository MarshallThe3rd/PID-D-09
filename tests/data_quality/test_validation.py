from datetime import datetime, timezone
import unittest

from src.data_quality.validation import (
    FieldPolicy,
    FieldRepresentation,
    normalize_timestamp,
    rainfall_field_policy,
    validate_fields,
)


POLICIES = {
    "moisture_pct": FieldPolicy(0, 100, 15, 45),
    "soil_temp_c": FieldPolicy(-20, 80, 18, 40),
    "air_temp_c": FieldPolicy(-50, 60, 20, 38),
    "humidity_pct": FieldPolicy(0, 100, 40, 95),
    "wind_ms": FieldPolicy(0, 75, 0, 10),
    "rain_mm": rainfall_field_policy(
        interval_duration_seconds=1,
        normal_intensity_mm_per_hour=300,
        hard_intensity_mm_per_hour=300,
    ),
    "solar_wm2": FieldPolicy(0, 1500, 0, 1100),
    "flow_lpm": FieldPolicy(0, 100, 0, 20),
}


class PhysicalBoundsTests(unittest.TestCase):
    def test_inclusive_hard_boundaries_are_accepted(self):
        hard_ranges = {
            "moisture_pct": (0, 100),
            "soil_temp_c": (-20, 80),
            "air_temp_c": (-50, 60),
            "humidity_pct": (0, 100),
            "wind_ms": (0, 75),
            "rain_mm": (0, 300 / 3600),
            "solar_wm2": (0, 1500),
            "flow_lpm": (0, 100),
        }
        for field, (lower, upper) in hard_ranges.items():
            with self.subTest(field=field, endpoint="lower"):
                result = validate_fields({field: lower}, POLICIES)
                self.assertEqual(result.values[field], lower)
                self.assertNotIn("OUT_OF_HARD_RANGE", [issue.code for issue in result.issues])
            with self.subTest(field=field, endpoint="upper"):
                result = validate_fields({field: upper}, POLICIES)
                self.assertEqual(result.values[field], upper)
                self.assertNotIn("OUT_OF_HARD_RANGE", [issue.code for issue in result.issues])

    def test_values_outside_either_hard_boundary_are_excluded(self):
        cases = {
            "moisture_pct": (-0.001, 100.001),
            "soil_temp_c": (-20.001, 80.001),
            "air_temp_c": (-50.001, 60.001),
            "humidity_pct": (-0.001, 100.001),
            "wind_ms": (-0.001, 75.001),
            "rain_mm": (-0.000001, 300 / 3600 + 0.000001),
            "solar_wm2": (-0.001, 1500.001),
            "flow_lpm": (-0.001, 100.001),
        }
        for field, (lower, upper) in cases.items():
            for value in (lower, upper):
                with self.subTest(field=field, value=value):
                    result = validate_fields({field: value}, POLICIES)
                    self.assertNotIn(field, result.values)
                    self.assertEqual(result.issues[0].code, "OUT_OF_HARD_RANGE")

    def test_normal_range_boundary_is_inclusive_and_outlier_is_retained_with_warning(self):
        result = validate_fields(
            {"moisture_pct": 45, "air_temp_c": 19},
            POLICIES,
        )
        self.assertEqual(result.values, {"moisture_pct": 45, "air_temp_c": 19})
        self.assertEqual(
            [(issue.field, issue.code, issue.severity) for issue in result.issues],
            [("air_temp_c", "OUT_OF_NORMAL_RANGE", "warning")],
        )

    def test_rainfall_bounds_scale_with_interval_and_separate_normal_from_hard(self):
        policy = rainfall_field_policy(
            interval_duration_seconds=2,
            normal_intensity_mm_per_hour=300,
            hard_intensity_mm_per_hour=600,
        )
        result = validate_fields({"rain_mm": 0.2}, {"rain_mm": policy})
        self.assertEqual(result.values["rain_mm"], 0.2)
        self.assertEqual(result.issues[0].code, "OUT_OF_NORMAL_RANGE")
        self.assertEqual(result.issues[0].bounds, (0.0, 1 / 6))

        too_much = validate_fields({"rain_mm": 1 / 3 + 0.0001}, {"rain_mm": policy})
        self.assertNotIn("rain_mm", too_much.values)
        self.assertEqual(too_much.issues[0].code, "OUT_OF_HARD_RANGE")


class NormalizationAndPartialResultTests(unittest.TestCase):
    def test_only_explicit_temperature_and_moisture_formats_are_normalized(self):
        result = validate_fields(
            {"air_temp_c": "68", "moisture_pct": "0.3"},
            POLICIES,
            representations={
                "air_temp_c": FieldRepresentation(unit="F"),
                "moisture_pct": FieldRepresentation(format="fraction"),
            },
        )
        self.assertEqual(result.values, {"air_temp_c": 20.0, "moisture_pct": 30.0})
        self.assertEqual(result.issues, ())

    def test_normalized_values_are_checked_at_inclusive_hard_boundaries(self):
        temperatures = validate_fields(
            {"air_temp_c": "-58", "soil_temp_c": "176"},
            POLICIES,
            representations={
                "air_temp_c": FieldRepresentation(unit="F"),
                "soil_temp_c": FieldRepresentation(unit="F"),
            },
        )
        self.assertEqual(temperatures.values, {"air_temp_c": -50.0, "soil_temp_c": 80.0})
        self.assertEqual(
            [issue.code for issue in temperatures.issues],
            ["OUT_OF_NORMAL_RANGE", "OUT_OF_NORMAL_RANGE"],
        )

        moisture = validate_fields(
            {"moisture_pct": "1"},
            POLICIES,
            representations={"moisture_pct": FieldRepresentation(format="fraction")},
        )
        self.assertEqual(moisture.values["moisture_pct"], 100.0)
        self.assertEqual(moisture.issues[0].code, "OUT_OF_NORMAL_RANGE")

        outside = validate_fields(
            {"moisture_pct": "1.0001"},
            POLICIES,
            representations={"moisture_pct": FieldRepresentation(format="fraction")},
        )
        self.assertNotIn("moisture_pct", outside.values)
        self.assertEqual(outside.issues[0].code, "OUT_OF_HARD_RANGE")

    def test_fraction_is_not_inferred_from_value_magnitude(self):
        result = validate_fields({"moisture_pct": 0.3}, POLICIES)
        self.assertEqual(result.values["moisture_pct"], 0.3)
        self.assertEqual(result.issues[0].code, "OUT_OF_NORMAL_RANGE")

    def test_out_of_normal_numeric_string_is_retained_as_normalized_number(self):
        result = validate_fields({"air_temp_c": "19"}, POLICIES)
        self.assertEqual(result.values["air_temp_c"], 19.0)
        self.assertEqual(result.issues[0].code, "OUT_OF_NORMAL_RANGE")

    def test_ambiguous_strings_and_unsupported_representations_are_excluded(self):
        result = validate_fields(
            {"air_temp_c": "20 C", "soil_temp_c": "68", "wind_ms": "1,5"},
            POLICIES,
            representations={
                "soil_temp_c": FieldRepresentation(unit="K"),
            },
        )
        self.assertEqual(result.values, {})
        self.assertEqual(
            [(issue.field, issue.code) for issue in result.issues],
            [
                ("air_temp_c", "INVALID_NUMERIC"),
                ("soil_temp_c", "UNSUPPORTED_REPRESENTATION"),
                ("wind_ms", "INVALID_NUMERIC"),
            ],
        )

    def test_invalid_missing_fields_do_not_discard_other_values_or_get_defaulted(self):
        result = validate_fields(
            {
                "air_temp_c": 25,
                "moisture_pct": -1,
                "soil_temp_c": None,
                "valve_open": False,
            },
            POLICIES,
            required_fields=("rain_mm", "soil_temp_c"),
        )
        self.assertEqual(result.values, {"air_temp_c": 25, "valve_open": False})
        self.assertEqual(
            [(issue.field, issue.code) for issue in result.issues],
            [
                ("rain_mm", "MISSING_VALUE"),
                ("moisture_pct", "OUT_OF_HARD_RANGE"),
                ("soil_temp_c", "MISSING_VALUE"),
            ],
        )
        self.assertNotIn("rain_mm", result.values)

    def test_null_values_and_boolean_numeric_values_are_not_accepted(self):
        result = validate_fields(
            {"air_temp_c": True, "humidity_pct": None},
            POLICIES,
        )
        self.assertEqual(result.values, {})
        self.assertEqual(
            [(issue.field, issue.code) for issue in result.issues],
            [("air_temp_c", "INVALID_NUMERIC"), ("humidity_pct", "MISSING_VALUE")],
        )


class PolicyValidationTests(unittest.TestCase):
    def test_field_policy_rejects_inconsistent_or_nonfinite_bounds(self):
        with self.assertRaises(ValueError):
            FieldPolicy(0, 10, -1, 5)
        with self.assertRaises(ValueError):
            FieldPolicy(0, float("inf"), 0, 5)

    def test_rainfall_policy_requires_explicit_coherent_parameters(self):
        with self.assertRaises(ValueError):
            rainfall_field_policy(
                interval_duration_seconds=0,
                normal_intensity_mm_per_hour=300,
                hard_intensity_mm_per_hour=300,
            )
        with self.assertRaises(ValueError):
            rainfall_field_policy(
                interval_duration_seconds=1,
                normal_intensity_mm_per_hour=301,
                hard_intensity_mm_per_hour=300,
            )

    def test_missing_fields_are_not_reported_unless_caller_marks_them_required(self):
        result = validate_fields({}, {"air_temp_c": POLICIES["air_temp_c"]})
        self.assertEqual(result.values, {})
        self.assertEqual(result.issues, ())


class TimestampNormalizationTests(unittest.TestCase):
    def test_canonical_utc_suffix_is_accepted(self):
        result = normalize_timestamp(
            "2026-11-26T17:00:01Z",
            format="iso8601",
        )

        self.assertEqual(
            result,
            datetime(2026, 11, 26, 17, 0, 1, tzinfo=timezone.utc),
        )

    def test_iso_timestamp_with_offset_is_normalized_to_utc(self):
        result = normalize_timestamp(
            "2026-11-27T00:00:01+07:00",
            format="iso8601",
        )

        self.assertEqual(
            result,
            datetime(2026, 11, 26, 17, 0, 1, tzinfo=timezone.utc),
        )

    def test_explicit_epoch_milliseconds_are_normalized_to_utc(self):
        result = normalize_timestamp(1795712401000, format="unix_epoch_ms")

        self.assertEqual(
            result,
            datetime(2026, 11, 26, 17, 0, 1, tzinfo=timezone.utc),
        )

    def test_naive_or_ambiguous_timestamps_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "explicit UTC offset"):
            normalize_timestamp("2026-11-27T00:00:01", format="iso8601")
        with self.assertRaisesRegex(ValueError, "ISO 8601"):
            normalize_timestamp(1795712401000, format="iso8601")
        with self.assertRaisesRegex(ValueError, "ISO 8601"):
            normalize_timestamp("not-a-timestamp", format="iso8601")

    def test_unsupported_format_and_invalid_epoch_values_are_rejected(self):
        for value, value_format in (
            ("2026-11-27T00:00:01Z", "unix_seconds"),
            (True, "unix_epoch_ms"),
            (1795712401000.0, "unix_epoch_ms"),
            (10**30, "unix_epoch_ms"),
        ):
            with self.subTest(value=value, value_format=value_format):
                with self.assertRaises(ValueError):
                    normalize_timestamp(value, format=value_format)


if __name__ == "__main__":
    unittest.main()
