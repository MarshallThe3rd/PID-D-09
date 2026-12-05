import contextlib
import io
import unittest

from src.simulator.cli import main


class TimelineCliTests(unittest.TestCase):
    def assert_cli_error(self, arguments: list[str], expected_message: str) -> None:
        output = io.StringIO()

        with contextlib.redirect_stderr(output), self.assertRaises(SystemExit) as error:
            main(arguments)

        self.assertEqual(error.exception.code, 2)
        self.assertIn(expected_message, output.getvalue())

    def test_default_command_reports_default_slot_count_and_seed(self):
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            status = main([])

        self.assertEqual(status, 0)
        self.assertIn("Seed: 42", output.getvalue())
        self.assertIn("Device count from default SPEC topology: 20", output.getvalue())
        self.assertIn("Logical event slots: 12096000", output.getvalue())
        self.assertIn("no telemetry records are generated", output.getvalue())

    def test_custom_range_cadence_and_seed_are_reported_and_counted(self):
        output = io.StringIO()

        with contextlib.redirect_stdout(output):
            status = main(
                [
                    "--start",
                    "2026-11-27T00:00:00+07:00",
                    "--end",
                    "2026-11-27T00:00:05+07:00",
                    "--cadence",
                    "2",
                    "--seed",
                    "7",
                ]
            )

        self.assertEqual(status, 0)
        self.assertIn("Cadence seconds: 2", output.getvalue())
        self.assertIn("Seed: 7", output.getvalue())
        self.assertIn("timestamps mark interval ends", output.getvalue())
        self.assertIn("Logical event slots: 40", output.getvalue())

    def test_naive_datetime_is_rejected(self):
        self.assert_cli_error(
            ["--start", "2026-11-27T00:00:00"],
            "must include a UTC offset",
        )

    def test_zero_cadence_is_rejected(self):
        self.assert_cli_error(["--cadence", "0"], "cadence_seconds must be positive")

    def test_start_at_or_after_end_is_rejected(self):
        cases = (
            (
                "2026-11-27T00:00:00+07:00",
                "2026-11-27T00:00:00+07:00",
            ),
            (
                "2026-11-28T00:00:00+07:00",
                "2026-11-27T00:00:00+07:00",
            ),
        )
        for start, end in cases:
            with self.subTest(start=start, end=end):
                self.assert_cli_error(
                    ["--start", start, "--end", end],
                    "start must be earlier than end",
                )

    def test_non_integer_seed_is_rejected(self):
        self.assert_cli_error(
            ["--seed", "not-an-integer"],
            "invalid int value",
        )
