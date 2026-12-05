"""Yield fixed-size batches from one-pass iterables without loading all input."""

from collections.abc import Iterable, Iterator
from typing import TypeVar


DEFAULT_BATCH_SIZE = 10_000

T = TypeVar("T")


def iter_chunks(
    records: Iterable[T], batch_size: int = DEFAULT_BATCH_SIZE
) -> Iterator[list[T]]:
    """Yield ordered batches; memory used by this helper is bounded by batch size."""
    if isinstance(batch_size, bool) or not isinstance(batch_size, int):
        raise TypeError("batch_size must be an integer")
    if batch_size <= 0:
        raise ValueError("batch_size must be positive")

    return _iter_validated_chunks(records, batch_size)


def _iter_validated_chunks(
    records: Iterable[T], batch_size: int
) -> Iterator[list[T]]:
    chunk: list[T] = []
    for record in records:
        chunk.append(record)
        if len(chunk) == batch_size:
            yield chunk
            chunk = []

    if chunk:
        yield chunk
