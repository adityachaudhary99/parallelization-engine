import time

import numpy as np

from src.celery_app import app
from src.tasks.base import BaseTask


@app.task(base=BaseTask, bind=True, soft_time_limit=600, time_limit=900)
def prime_sieve(self, limit: int) -> dict:
    """Find all prime numbers up to a given limit using the Sieve of Eratosthenes."""
    start = time.monotonic()

    if limit < 2:
        return {"primes_count": 0, "largest_prime": None, "elapsed_seconds": 0}

    sieve = [True] * (limit + 1)
    sieve[0] = sieve[1] = False

    for i in range(2, int(limit**0.5) + 1):
        if sieve[i]:
            for j in range(i * i, limit + 1, i):
                sieve[j] = False

    primes = [i for i, is_prime in enumerate(sieve) if is_prime]
    elapsed = round(time.monotonic() - start, 4)

    return {
        "primes_count": len(primes),
        "largest_prime": primes[-1] if primes else None,
        "first_10": primes[:10],
        "last_10": primes[-10:],
        "elapsed_seconds": elapsed,
    }


@app.task(base=BaseTask, bind=True, soft_time_limit=600, time_limit=900)
def matrix_multiply(self, size: int) -> dict:
    """Generate two random NxN matrices and multiply them."""
    start = time.monotonic()

    a = np.random.rand(size, size)
    b = np.random.rand(size, size)
    result = np.matmul(a, b)

    elapsed = round(time.monotonic() - start, 4)

    return {
        "matrix_size": f"{size}x{size}",
        "result_shape": list(result.shape),
        "result_sum": round(float(result.sum()), 4),
        "result_mean": round(float(result.mean()), 4),
        "elapsed_seconds": elapsed,
    }
