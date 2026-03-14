from src.tasks.cpu_intensive import matrix_multiply, prime_sieve


class TestPrimeSieve:
    def test_small_limit(self):
        result = prime_sieve(20)
        assert result["primes_count"] == 8
        assert result["first_10"] == [2, 3, 5, 7, 11, 13, 17, 19]

    def test_limit_below_2(self):
        result = prime_sieve(1)
        assert result["primes_count"] == 0
        assert result["largest_prime"] is None

    def test_large_limit(self):
        result = prime_sieve(10000)
        assert result["primes_count"] == 1229  # Known count of primes below 10000
        assert result["largest_prime"] == 9973
        assert result["elapsed_seconds"] >= 0

    def test_limit_of_2(self):
        result = prime_sieve(2)
        assert result["primes_count"] == 1
        assert result["largest_prime"] == 2


class TestMatrixMultiply:
    def test_small_matrix(self):
        result = matrix_multiply(10)
        assert result["matrix_size"] == "10x10"
        assert result["result_shape"] == [10, 10]
        assert result["elapsed_seconds"] >= 0

    def test_result_has_numeric_fields(self):
        result = matrix_multiply(5)
        assert isinstance(result["result_sum"], float)
        assert isinstance(result["result_mean"], float)
