import random
import unittest

from src.simulator.measurements import sample_measurements
from src.simulator.randomness import create_rng


class MeasurementSamplingTests(unittest.TestCase):
    def test_seeded_runs_repeat_values_for_the_same_device_order(self):
        def generate(seed: int):
            rng = create_rng(seed)
            return (
                sample_measurements("soil_sensor", rng),
                sample_measurements("weather_station", rng),
                sample_measurements("irrigation_valve", rng, valve_open=True),
            )

        self.assertEqual(generate(42), generate(42))
        self.assertNotEqual(generate(42), generate(43))

    def test_samples_use_only_the_measurements_and_normal_ranges_in_spec(self):
        rng = create_rng(42)
        soil = sample_measurements("soil_sensor", rng)
        weather = sample_measurements("weather_station", rng)
        valve = sample_measurements("irrigation_valve", rng)

        self.assertEqual(set(soil), {"moisture_pct", "soil_temp_c"})
        self.assertGreaterEqual(soil["moisture_pct"], 15)
        self.assertLessEqual(soil["moisture_pct"], 45)
        self.assertGreaterEqual(soil["soil_temp_c"], 18)
        self.assertLessEqual(soil["soil_temp_c"], 40)

        self.assertEqual(
            set(weather),
            {"air_temp_c", "humidity_pct", "wind_ms", "rain_mm", "solar_wm2"},
        )
        self.assertGreaterEqual(weather["air_temp_c"], 20)
        self.assertLessEqual(weather["air_temp_c"], 38)
        self.assertGreaterEqual(weather["humidity_pct"], 40)
        self.assertLessEqual(weather["humidity_pct"], 95)
        self.assertGreaterEqual(weather["wind_ms"], 0)
        self.assertLessEqual(weather["wind_ms"], 10)
        self.assertGreaterEqual(weather["rain_mm"], 0)
        self.assertLessEqual(weather["rain_mm"], 300 / 3600)
        self.assertGreaterEqual(weather["solar_wm2"], 0)
        self.assertLessEqual(weather["solar_wm2"], 1100)

        self.assertEqual(valve, {"valve_open": False, "flow_lpm": 0.0})

    def test_rainfall_bound_scales_with_interval_duration(self):
        weather = sample_measurements(
            "weather_station",
            create_rng(7),
            interval_duration_seconds=2,
        )

        self.assertLessEqual(weather["rain_mm"], 600 / 3600)

    def test_open_valve_flow_uses_the_specified_normal_variation(self):
        valve = sample_measurements(
            "irrigation_valve",
            create_rng(42),
            valve_open=True,
        )

        self.assertEqual(valve["valve_open"], True)
        self.assertGreaterEqual(valve["flow_lpm"], 9)
        self.assertLessEqual(valve["flow_lpm"], 11)

    def test_sampler_does_not_change_module_global_random_state(self):
        state_before = random.getstate()

        sample_measurements("weather_station", create_rng(42))

        self.assertEqual(random.getstate(), state_before)

    def test_invalid_device_and_configuration_inputs_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "device_type"):
            sample_measurements("unknown", create_rng(42))
        with self.assertRaisesRegex(ValueError, "positive"):
            sample_measurements(
                "weather_station",
                create_rng(42),
                interval_duration_seconds=0,
            )
        with self.assertRaisesRegex(ValueError, "boolean"):
            sample_measurements(
                "irrigation_valve",
                create_rng(42),
                valve_open=1,
            )


if __name__ == "__main__":
    unittest.main()
