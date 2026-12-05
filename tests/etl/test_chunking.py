import unittest

from src.etl.chunking import DEFAULT_BATCH_SIZE, iter_chunks


class IterChunksTests(unittest.TestCase):
    def test_empty_input_yields_no_chunks(self):
        self.assertEqual(list(iter_chunks([], batch_size=3)), [])

    def test_exact_batch_boundary_yields_full_chunk_only(self):
        self.assertEqual(
            list(iter_chunks(range(6), batch_size=3)),
            [[0, 1, 2], [3, 4, 5]],
        )

    def test_input_over_batch_boundary_yields_bounded_final_chunk(self):
        self.assertEqual(
            list(iter_chunks(range(7), batch_size=3)),
            [[0, 1, 2], [3, 4, 5], [6]],
        )

    def test_default_batch_size_is_ten_thousand(self):
        self.assertEqual(DEFAULT_BATCH_SIZE, 10_000)
        chunks = list(iter_chunks(range(DEFAULT_BATCH_SIZE + 1)))
        self.assertEqual([len(chunk) for chunk in chunks], [10_000, 1])

    def test_generator_is_consumed_once(self):
        class OnePass:
            def __init__(self):
                self.iterations = 0

            def __iter__(self):
                self.iterations += 1
                if self.iterations > 1:
                    raise AssertionError("source was iterated more than once")
                yield from range(5)

        source = OnePass()
        self.assertEqual(
            list(iter_chunks(source, batch_size=2)), [[0, 1], [2, 3], [4]]
        )
        self.assertEqual(source.iterations, 1)

    def test_generator_is_consumed_only_as_chunks_are_requested(self):
        consumed = []

        def source():
            for value in range(5):
                consumed.append(value)
                yield value

        chunks = iter_chunks(source(), batch_size=2)
        self.assertEqual(next(chunks), [0, 1])
        self.assertEqual(consumed, [0, 1])

    def test_invalid_batch_sizes_are_rejected_eagerly(self):
        for batch_size in (0, -1):
            with self.subTest(batch_size=batch_size):
                with self.assertRaises(ValueError):
                    iter_chunks([], batch_size=batch_size)

        for batch_size in (True, 1.5, "2", None):
            with self.subTest(batch_size=batch_size):
                with self.assertRaises(TypeError):
                    iter_chunks([], batch_size=batch_size)

    def test_source_iteration_errors_propagate(self):
        source_error = RuntimeError("source failed")

        def failing_source():
            yield 1
            yield 2
            raise source_error

        chunks = iter_chunks(failing_source(), batch_size=2)
        self.assertEqual(next(chunks), [1, 2])
        with self.assertRaisesRegex(RuntimeError, "source failed") as raised:
            next(chunks)
        self.assertIs(raised.exception, source_error)


if __name__ == "__main__":
    unittest.main()
