import unittest
from datetime import date

from src.master_data import (
    AlertThresholds,
    ConfigurationValidationError,
    CropDefaults,
    CropStage,
    SoilDefaults,
    approved_defaults,
)


class ApprovedDefaultsTests(unittest.TestCase):
    def test_defaults_match_values_and_units_in_spec(self) -> None:
        defaults = approved_defaults()

        self.assertEqual(defaults.site.location, "Malang, East Java, Indonesia")
        self.assertEqual(defaults.site.latitude_deg, -7.9666)
        self.assertEqual(defaults.site.elevation_m, 500.0)
        self.assertEqual(defaults.site.wind_measurement_height_m, 2.0)
        self.assertEqual(defaults.site.block_area_m2, 10.0)
        self.assertEqual(defaults.crop.crop_name, "maize")
        self.assertEqual(defaults.crop.planting_date, date(2026, 11, 1))
        self.assertEqual(defaults.crop.planting_timezone, "Asia/Jakarta")
        self.assertEqual(
            [(stage.first_day, stage.last_day) for stage in defaults.crop.stages],
            [(0, 20), (21, 55), (56, 95), (96, 119)],
        )
        self.assertEqual(
            [
                (
                    stage.kc_start,
                    stage.kc_end,
                    stage.root_depth_start_m,
                    stage.root_depth_end_m,
                )
                for stage in defaults.crop.stages
            ],
            [
                (0.30, 0.30, 0.20, 0.20),
                (0.30, 1.20, 0.20, 0.80),
                (1.20, 1.20, 0.80, 1.00),
                (1.20, 0.60, 1.00, 1.00),
            ],
        )
        self.assertEqual(
            (
                defaults.soil.target_vwc_pct,
                defaults.soil.field_capacity_vwc_pct,
                defaults.soil.wilting_point_vwc_pct,
            ),
            (30.0, 35.0, 15.0),
        )
        self.assertEqual(defaults.soil.rainfall_infiltration_factor, 0.80)
        self.assertEqual(defaults.soil.alpha, 0.30)
        self.assertEqual(defaults.valve.nominal_flow_lpm, 10.0)
        self.assertEqual(defaults.valve.normal_variation_fraction, 0.10)
        self.assertEqual(defaults.valve.hard_capacity_lpm, 100.0)
        self.assertEqual(defaults.alerts.soil_moisture_low_pct, 15.0)
        self.assertEqual(defaults.alerts.soil_moisture_high_pct, 45.0)
        self.assertEqual(defaults.alerts.soil_temperature_low_c, 18.0)
        self.assertEqual(defaults.alerts.soil_temperature_high_c, 40.0)
        self.assertEqual(defaults.recommendation.irrigation_deficit_threshold_mm, 20.0)

    def test_rainfall_limit_is_derived_from_intensity_and_interval(self) -> None:
        bounds = approved_defaults().rainfall.bounds_for_interval()
        self.assertEqual(bounds.interval_duration_s, 1.0)
        self.assertAlmostEqual(bounds.normal_max_mm_per_interval, 300 / 3600)
        self.assertEqual(
            bounds.normal_max_mm_per_interval, bounds.hard_max_mm_per_interval
        )
        longer_interval = approved_defaults().rainfall.bounds_for_interval(2.0)
        self.assertAlmostEqual(longer_interval.normal_max_mm_per_interval, 600 / 3600)

    def test_invalid_soil_order_is_rejected(self) -> None:
        with self.assertRaisesRegex(ConfigurationValidationError, "wilting point"):
            SoilDefaults(30, 35, 30, 0.8, 0.3, 30, 0, 0, 0)

    def test_alpha_must_be_between_zero_and_one_inclusively(self) -> None:
        for alpha in (-0.01, 1.01):
            with self.subTest(alpha=alpha):
                with self.assertRaisesRegex(ConfigurationValidationError, "alpha"):
                    SoilDefaults(30, 35, 15, 0.8, alpha, 30, 0, 0, 0)

        for alpha in (0.0, 1.0):
            with self.subTest(alpha=alpha):
                SoilDefaults(30, 35, 15, 0.8, alpha, 30, 0, 0, 0)

    def test_invalid_alert_threshold_order_is_rejected(self) -> None:
        with self.assertRaisesRegex(ConfigurationValidationError, "soil moisture"):
            AlertThresholds(45, 15, 18, 40)

    def test_crop_stages_must_cover_active_days_without_gaps(self) -> None:
        with self.assertRaisesRegex(ConfigurationValidationError, "contiguous"):
            CropDefaults(
                "maize",
                date(2026, 11, 1),
                "Asia/Jakarta",
                0,
                2,
                (
                    CropStage("first", 0, 0, 0.3, 0.3, 0.2, 0.2),
                    CropStage("second", 2, 2, 0.3, 0.3, 0.2, 0.2),
                ),
            )


if __name__ == "__main__":
    unittest.main()
