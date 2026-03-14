from unittest.mock import MagicMock, patch

from cli.submit import submit_task


class TestSubmitTask:
    @patch("cli.submit.app")
    def test_submit_with_queue(self, mock_app):
        mock_result = MagicMock()
        mock_result.id = "test-task-id-123"
        mock_app.send_task.return_value = mock_result

        result = submit_task(
            "src.tasks.cpu_intensive.prime_sieve",
            {"limit": 1000},
            queue="cpu_intensive",
        )

        mock_app.send_task.assert_called_once_with(
            "src.tasks.cpu_intensive.prime_sieve",
            kwargs={"limit": 1000},
            queue="cpu_intensive",
        )
        assert result.id == "test-task-id-123"

    @patch("cli.submit.app")
    def test_submit_without_queue(self, mock_app):
        mock_result = MagicMock()
        mock_result.id = "test-task-id-456"
        mock_app.send_task.return_value = mock_result

        submit_task(
            "src.tasks.io_bound.fetch_url",
            {"url": "https://example.com"},
        )

        mock_app.send_task.assert_called_once_with(
            "src.tasks.io_bound.fetch_url",
            kwargs={"url": "https://example.com"},
        )
