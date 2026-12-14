import math
import random
import string
import time
from collections.abc import Iterable


DEFAULT_SIZES = (100, 250, 500, 1_000, 2_500, 5_000, 10_000, 25_000, 50_000, 100_000)


def _validate_search(seed: str, start: int, length: int) -> None:
    if len(seed) < 2:
        raise ValueError("Seed must contain at least two characters.")
    if start < 0:
        raise ValueError("Start must be non-negative.")
    if length < 0:
        raise ValueError("Length must be non-negative.")


def find_substring_naive(seed: str, start: int, length: int) -> str:
    """Return a substring using the character-by-character search (zero-based start)."""
    _validate_search(seed, start, length)

    result = []
    for offset in range(length):
        index = start + offset
        while index >= len(seed):
            block = (math.isqrt(1 + 8 * (index - len(seed))) - 1) // 2
            next_block = block + 1
            block_end = len(seed) + next_block * (next_block + 1) // 2
            index = block_end - index + block - 1
        result.append(seed[index])
    return "".join(result)


def _find_substring_optimized(seed: str, start: int, length: int) -> str:
    if length == 0:
        return ""
    if start + length <= len(seed):
        return seed[start : start + length]
    if start < len(seed):
        prefix_length = len(seed) - start
        return seed[start:] + _find_substring_optimized(
            seed, len(seed), length - prefix_length
        )

    normalized_start = start - len(seed)
    block_index = (math.isqrt(8 * normalized_start + 1) - 1) // 2
    next_block = math.comb(block_index + 2, 2)
    chunks = []

    while normalized_start + length >= next_block:
        chunk_length = next_block - normalized_start
        chunks.append(
            _find_substring_optimized(seed, block_index, chunk_length)[::-1]
        )
        length -= chunk_length
        normalized_start = next_block
        block_index += 1
        next_block = math.comb(block_index + 2, 2)

    if length > 0:
        block_start = math.comb(block_index + 1, 2)
        offset = normalized_start - block_start
        source_start = 2 * block_index + 1 - offset - length
        chunks.append(_find_substring_optimized(seed, source_start, length)[::-1])

    return "".join(chunks)


def find_substring_optimized(seed: str, start: int, length: int) -> str:
    """Return a substring by reading whole generated blocks where possible."""
    _validate_search(seed, start, length)
    return _find_substring_optimized(seed, start, length)


def generate_random_seed(length: int, rng: random.Random | None = None) -> str:
    """Generate a random seed containing lowercase ASCII letters."""
    if length < 2:
        raise ValueError("Seed length must be at least two.")
    generator = rng if rng is not None else random.Random()
    return "".join(generator.choice(string.ascii_lowercase) for _ in range(length))


def benchmark(
    sizes: Iterable[int] = DEFAULT_SIZES,
    repetitions: int = 3,
    seed_length: int = 16,
    max_start_offset: int = 1_000_000,
    random_seed: int | None = None,
) -> list[tuple[int, float, float]]:
    """Measure average execution times; each result is (size, naive, optimized)."""
    if repetitions < 1:
        raise ValueError("Repetitions must be at least one.")
    if seed_length < 2:
        raise ValueError("Seed length must be at least two.")
    if max_start_offset < 0:
        raise ValueError("Maximum start offset must be non-negative.")

    rng = random.Random(random_seed)
    results = []

    for size in sizes:
        if size < 0:
            raise ValueError("Every size must be non-negative.")

        seed = generate_random_seed(seed_length, rng)
        start = seed_length + rng.randint(0, max_start_offset)

        # Check correctness outside the timed section.
        if find_substring_naive(seed, start, size) != find_substring_optimized(
            seed, start, size
        ):
            raise AssertionError(f"Solutions disagree for size {size}.")

        naive_samples = []
        optimized_samples = []
        for _ in range(repetitions):
            began = time.perf_counter()
            find_substring_naive(seed, start, size)
            naive_samples.append(time.perf_counter() - began)

            began = time.perf_counter()
            find_substring_optimized(seed, start, size)
            optimized_samples.append(time.perf_counter() - began)

        results.append(
            (
                size,
                sum(naive_samples) / repetitions,
                sum(optimized_samples) / repetitions,
            )
        )

    return results


if __name__ == "__main__":
    print(f"{'n':>10} {'naive (s)':>14} {'optimized (s)':>16}")
    for size, naive_time, optimized_time in benchmark():
        print(f"{size:10d} {naive_time:14.6f} {optimized_time:16.6f}")
