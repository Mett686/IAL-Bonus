import math
import random
import statistics
import string
import sys
import timeit
from collections.abc import Callable, Iterable
from pathlib import Path


DEFAULT_SIZES = (
  10_000,
  25_000,
  50_000,
  100_000,
  250_000,
  500_000,
  1_000_000,
  250_000_000,
  500_000_000,
  1_000_000_000
)
PASSWORD_LENGTHS = (10, 50, 100, 500)
BenchmarkResult = tuple[int, int, float, float]
_TARGET_SAMPLE_SECONDS = 0.01
_MAX_BATCH_ITERATIONS = 1_000_000


def _validate_search(seed: str, start: int, length: int) -> None:
  if len(seed) < 2:
    raise ValueError("Seed must contain at least two characters.")
  if start < 0:
    raise ValueError("Start must be non-negative.")
  if length < 0:
    raise ValueError("Length must be non-negative.")


def find_substring_naive(seed: str, start: int, length: int) -> str:
  """Generate the sequence from its seed, then return the requested substring."""
  _validate_search(seed, start, length)

  target = start + length
  sequence = list(seed)
  block_index = 0
  while len(sequence) < target:
    block = sequence[block_index : 2 * block_index + 1]
    sequence.extend(reversed(block))
    block_index += 1
  return "".join(sequence[start:target])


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


def _batch_iterations(function: Callable[[], object]) -> int:
  iterations = 1
  while True:
    elapsed = timeit.timeit(function, number=iterations)
    if elapsed >= _TARGET_SAMPLE_SECONDS / 10 or iterations >= _MAX_BATCH_ITERATIONS:
      break
    iterations = min(iterations * 10, _MAX_BATCH_ITERATIONS)

  if elapsed <= 0:
    return _MAX_BATCH_ITERATIONS
  estimated_per_call = elapsed / iterations
  return min(
    _MAX_BATCH_ITERATIONS,
    max(1, math.ceil(_TARGET_SAMPLE_SECONDS / estimated_per_call)),
  )


def benchmark(
  sizes: Iterable[int] = DEFAULT_SIZES,
  password_lengths: Iterable[int] = PASSWORD_LENGTHS,
  repetitions: int = 7,
  seed_length: int = 32,
  random_seed: int | None = 42,
) -> list[BenchmarkResult]:
  """Measure each password length at each start position.

  Results contain (start_position, password_length, naive_seconds,
  optimized_seconds).
  """
  if repetitions < 1:
    raise ValueError("Repetitions must be at least one.")
  if seed_length < 2:
    raise ValueError("Seed length must be at least two.")
  password_lengths = tuple(password_lengths)
  if not password_lengths or any(length < 1 for length in password_lengths):
    raise ValueError("Password lengths must be positive.")

  rng = random.Random(random_seed)
  results = []

  for password_length in password_lengths:
    seed = generate_random_seed(seed_length, rng)
    for size in sizes:
      if size < 0:
        raise ValueError("Every start position must be non-negative.")
      start = size

      if find_substring_naive(seed, start, password_length) != (
        find_substring_optimized(seed, start, password_length)
      ):
        raise AssertionError(
          f"Solutions disagree for n={size}, "
          f"password length={password_length}."
        )

      naive_call = lambda: find_substring_naive(seed, start, password_length)
      optimized_call = lambda: find_substring_optimized(
        seed, start, password_length
      )
      naive_iterations = _batch_iterations(naive_call)
      optimized_iterations = _batch_iterations(optimized_call)
      naive_samples = []
      optimized_samples = []
      if sys.stdout.isatty():
        progress = f"Počítám n={size:,}, délka hesla={password_length}..."
        print(f"\r{progress:<70}", end="", flush=True)

      for repetition in range(repetitions):
        if repetition % 2 == 0:
          naive_samples.append(
            timeit.timeit(naive_call, number=naive_iterations) / naive_iterations
          )
          optimized_samples.append(
            timeit.timeit(
              optimized_call, number=optimized_iterations
            ) / optimized_iterations
          )
        else:
          optimized_samples.append(
            timeit.timeit(
              optimized_call, number=optimized_iterations
            ) / optimized_iterations
          )
          naive_samples.append(
            timeit.timeit(naive_call, number=naive_iterations) / naive_iterations
          )

      results.append(
        (
          size,
          password_length,
          statistics.median(naive_samples),
          statistics.median(optimized_samples),
        )
      )

  return results


def save_benchmark_graph(
  results: Iterable[BenchmarkResult],
  output_dir: str | Path = Path(__file__).parent,
) -> list[Path]:
  """Save one log-log comparison chart for each password length."""
  import matplotlib

  matplotlib.use("Agg")
  import matplotlib.pyplot as plt

  rows = list(results)
  if not rows:
    raise ValueError("At least one benchmark result is required.")

  password_lengths = sorted({row[1] for row in rows})
  output_dir = Path(output_dir)
  output_paths = []

  for password_length in password_lengths:
    matching = sorted(row for row in rows if row[1] == password_length)
    sizes = [row[0] for row in matching]
    naive_times = [row[2] for row in matching]
    optimized_times = [row[3] for row in matching]
    fig, axis = plt.subplots(figsize=(10, 6))
    axis.plot(
      sizes,
      naive_times,
      marker="o",
      color="tab:blue",
      linestyle="--",
      label="Naivní řešení",
    )
    axis.plot(
      sizes,
      optimized_times,
      marker="o",
      color="tab:orange",
      linestyle="-",
      label="Optimalizované řešení",
    )

    axis.set_xscale("log")
    axis.set_yscale("log")
    axis.set_title(
      f"Porovnání časů vyhledávání (délka hesla {password_length})"
    )
    axis.set_xlabel("Počáteční index hledání n")
    axis.set_ylabel("Medián času na volání (s)")
    axis.grid(True, which="both", linestyle=":", alpha=0.6)
    axis.legend(loc="upper left")
    fig.tight_layout()

    output_path = output_dir / f"benchmark_{password_length}.png"
    fig.savefig(output_path, dpi=160)
    plt.close(fig)
    output_paths.append(output_path)

  return output_paths


if __name__ == "__main__":
  results = benchmark()
  if sys.stdout.isatty():
    print("\r" + " " * 70 + "\r", end="")
  print(
    f"{'n':>10} {'délka hesla':>13} "
    f"{'naivní (s)':>14} {'optimalizované (s)':>20} {'zrychlení':>12}"
  )
  print("-" * 75)
  for size, password_length, naive_time, optimized_time in results:
    print(
      f"{size:10,d} {password_length:13d} {naive_time:14.8f} "
      f"{optimized_time:20.8f} "
      f"{naive_time / optimized_time:11.2f}×"
    )
  save_benchmark_graph(results)
