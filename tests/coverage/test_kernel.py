import math
import unittest

from src.coverage.kernel import (
    DEFAULT_COVERAGE_THRESHOLD,
    DeviceMeasurementStatus,
    SensorMeasurement,
    ZoneConfidence,
    ZoneSoilStatus,
    aggregate_zone_soil,
    evaluate_device_measurement,
)


class DeviceMeasurementCoverageTests(unittest.TestCase):
    def test_five_minute_boundary_counts(self):
        cases = (
            (269, DeviceMeasurementStatus.INSUFFICIENT_COVERAGE),
            (270, DeviceMeasurementStatus.QUALIFIED),
            (271, DeviceMeasurementStatus.QUALIFIED),
        )
        for valid_count, expected_status in cases:
            with self.subTest(valid_count=valid_count):
                result = evaluate_device_measurement(
                    "soil-1", "soil_moisture", valid_count, 300
                )
                self.assertEqual(result.status, expected_status)

    def test_thirty_minute_boundary_counts(self):
        cases = (
            (1619, DeviceMeasurementStatus.INSUFFICIENT_COVERAGE),
            (1620, DeviceMeasurementStatus.QUALIFIED),
            (1621, DeviceMeasurementStatus.QUALIFIED),
        )
        for valid_count, expected_status in cases:
            with self.subTest(valid_count=valid_count):
                result = evaluate_device_measurement(
                    "soil-1", "soil_moisture", valid_count, 1800
                )
                self.assertEqual(result.status, expected_status)

    def test_reports_counts_coverage_and_threshold(self):
        result = evaluate_device_measurement(
            "soil-1", "soil_moisture", 270, 300
        )

        self.assertEqual(result.device_id, "soil-1")
        self.assertEqual(result.measurement, "soil_moisture")
        self.assertEqual(result.valid_count, 270)
        self.assertEqual(result.expected_count, 300)
        self.assertEqual(result.coverage_fraction, 0.9)
        self.assertEqual(result.threshold, DEFAULT_COVERAGE_THRESHOLD)

    def test_rejects_invalid_counts(self):
        invalid_counts = (
            (0, 0),
            (-1, 300),
            (301, 300),
            (1.5, 300),
            (True, 300),
            (1, False),
        )
        for valid_count, expected_count in invalid_counts:
            with self.subTest(
                valid_count=valid_count, expected_count=expected_count
            ):
                with self.assertRaises(ValueError):
                    evaluate_device_measurement(
                        "soil-1",
                        "soil_moisture",
                        valid_count,
                        expected_count,
                    )

    def test_rejects_invalid_thresholds(self):
        invalid_thresholds = (
            0,
            -0.1,
            1.01,
            math.nan,
            math.inf,
            True,
            "0.9",
        )
        for threshold in invalid_thresholds:
            with self.subTest(threshold=threshold):
                with self.assertRaises(ValueError):
                    evaluate_device_measurement(
                        "soil-1",
                        "soil_moisture",
                        270,
                        300,
                        threshold=threshold,
                    )

    def test_custom_valid_threshold_is_supported(self):
        result = evaluate_device_measurement(
            "soil-1", "soil_moisture", 8, 10, threshold=0.8
        )

        self.assertEqual(result.status, DeviceMeasurementStatus.QUALIFIED)


class ZoneSoilAggregationTests(unittest.TestCase):
    def test_averages_both_qualifying_sensors(self):
        result = aggregate_zone_soil(
            "zone-1",
            "soil_moisture",
            (
                SensorMeasurement("soil-1", 0.2, 270, 300),
                SensorMeasurement("soil-2", 0.4, 270, 300),
            ),
        )

        self.assertEqual(result.status, ZoneSoilStatus.BOTH_SENSORS)
        self.assertEqual(result.confidence, ZoneConfidence.NORMAL)
        self.assertAlmostEqual(result.value, 0.3)
        self.assertEqual(result.contributing_device_ids, ("soil-1", "soil-2"))
        self.assertEqual(
            tuple(sensor.status for sensor in result.sensor_statuses),
            (DeviceMeasurementStatus.QUALIFIED, DeviceMeasurementStatus.QUALIFIED),
        )

    def test_uses_one_qualifying_sensor_with_reduced_confidence(self):
        result = aggregate_zone_soil(
            "zone-1",
            "soil_moisture",
            (
                SensorMeasurement("soil-1", 0.2, 270, 300),
                SensorMeasurement("soil-2", 0.4, 269, 300),
            ),
        )

        self.assertEqual(result.status, ZoneSoilStatus.REDUCED_CONFIDENCE)
        self.assertEqual(result.confidence, ZoneConfidence.REDUCED)
        self.assertEqual(result.value, 0.2)
        self.assertEqual(result.contributing_device_ids, ("soil-1",))

    def test_withholds_zone_value_when_neither_sensor_qualifies(self):
        result = aggregate_zone_soil(
            "zone-1",
            "soil_moisture",
            (
                SensorMeasurement("soil-1", 0.2, 269, 300),
                SensorMeasurement("soil-2", 0.4, 268, 300),
            ),
        )

        self.assertEqual(result.status, ZoneSoilStatus.INSUFFICIENT_COVERAGE)
        self.assertEqual(result.confidence, ZoneConfidence.NONE)
        self.assertIsNone(result.value)
        self.assertEqual(result.contributing_device_ids, ())

    def test_missing_sensor_value_is_never_treated_as_zero(self):
        one_available_value = aggregate_zone_soil(
            "zone-1",
            "soil_moisture",
            (
                SensorMeasurement("soil-1", 0.2, 300, 300),
                SensorMeasurement("soil-2", None, 300, 300),
            ),
        )
        self.assertEqual(
            one_available_value.status, ZoneSoilStatus.REDUCED_CONFIDENCE
        )
        self.assertEqual(one_available_value.value, 0.2)
        self.assertEqual(
            one_available_value.contributing_device_ids, ("soil-1",)
        )

        result = aggregate_zone_soil(
            "zone-1",
            "soil_moisture",
            (
                SensorMeasurement("soil-1", None, 300, 300),
                SensorMeasurement("soil-2", None, 300, 300),
            ),
        )

        self.assertEqual(result.status, ZoneSoilStatus.INSUFFICIENT_COVERAGE)
        self.assertEqual(result.confidence, ZoneConfidence.NONE)
        self.assertIsNone(result.value)
        self.assertEqual(result.contributing_device_ids, ())

    def test_requires_two_distinct_sensor_readings(self):
        with self.assertRaises(ValueError):
            aggregate_zone_soil(
                "zone-1",
                "soil_moisture",
                (SensorMeasurement("soil-1", 0.2, 300, 300),),
            )

        with self.assertRaises(ValueError):
            aggregate_zone_soil(
                "zone-1",
                "soil_moisture",
                (
                    SensorMeasurement("soil-1", 0.2, 300, 300),
                    SensorMeasurement("soil-1", 0.4, 300, 300),
                ),
            )


if __name__ == "__main__":
    unittest.main()
