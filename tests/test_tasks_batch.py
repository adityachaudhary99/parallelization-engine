from src.tasks.batch import aggregate_results, process_batch, process_row


class TestProcessRow:
    def test_strips_whitespace(self):
        result = process_row({"name": "  Alice  ", "email": " a@b.com "})
        assert result["name"] == "Alice"
        assert result["email"] == "a@b.com"
        assert result["_processed"] is True

    def test_preserves_non_string_values(self):
        result = process_row({"id": 42, "score": 95.5})
        assert result["id"] == 42
        assert result["score"] == 95.5


class TestProcessBatch:
    def test_processes_all_rows(self):
        rows = [
            {"name": "Alice", "score": "90"},
            {"name": "Bob", "score": "85"},
            {"name": "Carol", "score": "95"},
        ]
        result = process_batch(rows)
        assert result["total"] == 3
        assert result["success"] == 3
        assert result["failed"] == 0

    def test_empty_batch(self):
        result = process_batch([])
        assert result["total"] == 0
        assert result["success"] == 0


class TestAggregateResults:
    def test_aggregates_multiple_batches(self):
        batch_results = [
            {
                "success": 10, "failed": 1, "total": 11,
                "elapsed_seconds": 0.5,
                "errors": [{"row_index": 5, "error": "bad data"}],
            },
            {
                "success": 20, "failed": 0, "total": 20,
                "elapsed_seconds": 0.3, "errors": [],
            },
            {
                "success": 15, "failed": 2, "total": 17,
                "elapsed_seconds": 0.4,
                "errors": [
                    {"row_index": 3, "error": "err1"},
                    {"row_index": 7, "error": "err2"},
                ],
            },
        ]
        result = aggregate_results(batch_results)
        assert result["batches_processed"] == 3
        assert result["total_rows"] == 48
        assert result["total_success"] == 45
        assert result["total_failed"] == 3
        assert result["error_count"] == 3
