from src.tasks.chained import extract_data, load_data, transform_data


class TestExtractData:
    def test_extract_returns_records(self):
        result = extract_data("test_source")
        assert result["stage"] == "extract"
        assert result["source"] == "test_source"
        assert result["record_count"] == 100
        assert len(result["records"]) == 100

    def test_extract_record_format(self):
        result = extract_data("test")
        record = result["records"][0]
        assert "id" in record
        assert "value" in record
        assert "score" in record


class TestTransformData:
    def test_transform_normalizes_scores(self):
        extracted = {
            "source": "test",
            "records": [
                {"id": 1, "value": "a", "score": 10.0},
                {"id": 2, "value": "b", "score": 5.0},
                {"id": 3, "value": "c", "score": 0.0},
            ],
        }
        result = transform_data(extracted)
        assert result["stage"] == "transform"
        # Record with max score should have normalized_score = 1.0
        max_record = next(r for r in result["records"] if r["id"] == 1)
        assert max_record["normalized_score"] == 1.0

    def test_transform_uppercases_values(self):
        extracted = {
            "source": "test",
            "records": [
                {"id": 1, "value": "hello", "score": 10.0},
            ],
        }
        result = transform_data(extracted)
        assert result["records"][0]["value"] == "HELLO"

    def test_transform_filters_low_scores(self):
        extracted = {
            "source": "test",
            "records": [
                {"id": 1, "value": "a", "score": 10.0},
                {"id": 2, "value": "b", "score": 0.0},
            ],
        }
        result = transform_data(extracted)
        assert result["input_count"] == 2
        # Only the record with score 10.0 (normalized=1.0) passes the >0.5 filter
        assert result["output_count"] == 1


class TestLoadData:
    def test_load_returns_completion(self):
        transformed = {
            "source": "test",
            "records": [
                {"id": 1, "value": "A", "score": 10.0, "normalized_score": 1.0},
                {"id": 2, "value": "B", "score": 8.0, "normalized_score": 0.8},
            ],
        }
        result = load_data(transformed)
        assert result["stage"] == "load"
        assert result["records_loaded"] == 2
        assert result["pipeline_complete"] is True


class TestETLPipeline:
    def test_full_pipeline_eager(self):
        """Test the full extract → transform → load chain in eager mode."""
        extracted = extract_data("integration_test")
        transformed = transform_data(extracted)
        result = load_data(transformed)

        assert result["pipeline_complete"] is True
        assert result["records_loaded"] > 0
