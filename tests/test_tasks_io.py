from unittest.mock import MagicMock, patch

from src.tasks.io_bound import fetch_url


class TestFetchUrl:
    @patch("src.tasks.io_bound.requests.get")
    def test_successful_fetch(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.content = b"Hello World"
        mock_response.headers = {"Content-Type": "text/html"}
        mock_get.return_value = mock_response

        result = fetch_url("https://example.com")

        assert result["url"] == "https://example.com"
        assert result["status_code"] == 200
        assert result["content_length"] == 11
        assert result["content_type"] == "text/html"
        assert result["elapsed_seconds"] >= 0

    @patch("src.tasks.io_bound.requests.get")
    def test_missing_content_type(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.content = b""
        mock_response.headers = {}
        mock_get.return_value = mock_response

        result = fetch_url("https://example.com")
        assert result["content_type"] == "unknown"
