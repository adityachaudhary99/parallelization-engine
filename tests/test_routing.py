from src.routing import TASK_QUEUES, TASK_ROUTES


class TestRouting:
    def test_four_queues_defined(self):
        queue_names = [q.name for q in TASK_QUEUES]
        assert "default" in queue_names
        assert "cpu_intensive" in queue_names
        assert "io_bound" in queue_names
        assert "dead_letter" in queue_names

    def test_cpu_tasks_routed_correctly(self):
        assert TASK_ROUTES["src.tasks.cpu_intensive.*"]["queue"] == "cpu_intensive"

    def test_io_tasks_routed_correctly(self):
        assert TASK_ROUTES["src.tasks.io_bound.*"]["queue"] == "io_bound"

    def test_chained_tasks_use_default_queue(self):
        assert TASK_ROUTES["src.tasks.chained.*"]["queue"] == "default"

    def test_batch_tasks_use_default_queue(self):
        assert TASK_ROUTES["src.tasks.batch.*"]["queue"] == "default"

    def test_dead_letter_queue_has_dlx_exchange(self):
        dlq = next(q for q in TASK_QUEUES if q.name == "dead_letter")
        assert dlq.exchange.name == "dlx"

    def test_queues_have_dead_letter_args(self):
        default_queue = next(q for q in TASK_QUEUES if q.name == "default")
        assert default_queue.queue_arguments["x-dead-letter-exchange"] == "dlx"
        assert default_queue.queue_arguments["x-dead-letter-routing-key"] == "dead_letter"
