"""Seeded pseudo-random generators for simulator components."""

from random import Random


def create_rng(seed: int) -> Random:
    """Return an isolated PRNG that callers can inject into generators."""
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed must be an integer")
    return Random(seed)
