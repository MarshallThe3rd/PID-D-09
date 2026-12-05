import random
import unittest

from src.simulator.randomness import create_rng


class SeededRandomTests(unittest.TestCase):
    @staticmethod
    def generate_values(rng: random.Random) -> list[float]:
        return [rng.random() for _ in range(12)]

    def test_equal_seeds_produce_equal_sequences(self):
        self.assertEqual(
            self.generate_values(create_rng(42)),
            self.generate_values(create_rng(42)),
        )

    def test_different_seeds_produce_different_sequences(self):
        self.assertNotEqual(
            self.generate_values(create_rng(42)),
            self.generate_values(create_rng(43)),
        )

    def test_reinitialized_generator_repeats_its_sequence(self):
        first = create_rng(2026)
        initial_values = self.generate_values(first)
        first.random()

        restarted = create_rng(2026)

        self.assertEqual(initial_values, self.generate_values(restarted))

    def test_creating_local_generator_does_not_change_module_random_state(self):
        state_before = random.getstate()

        create_rng(42)

        self.assertEqual(random.getstate(), state_before)

    def test_seed_must_be_an_integer(self):
        with self.assertRaisesRegex(TypeError, "integer"):
            create_rng(True)

        with self.assertRaisesRegex(TypeError, "integer"):
            create_rng("42")  # type: ignore[arg-type]
