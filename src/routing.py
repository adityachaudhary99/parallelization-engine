from kombu import Exchange, Queue

# Exchanges
default_exchange = Exchange("default", type="direct")
dlx_exchange = Exchange("dlx", type="direct")

# Dead-letter queue — tasks that exhaust all retries end up here
dead_letter_queue = Queue(
    "dead_letter",
    exchange=dlx_exchange,
    routing_key="dead_letter",
)

# Task queues with dead-letter routing
TASK_QUEUES = (
    Queue(
        "default",
        exchange=default_exchange,
        routing_key="default",
        queue_arguments={
            "x-dead-letter-exchange": "dlx",
            "x-dead-letter-routing-key": "dead_letter",
        },
    ),
    Queue(
        "cpu_intensive",
        exchange=default_exchange,
        routing_key="cpu_intensive",
        queue_arguments={
            "x-dead-letter-exchange": "dlx",
            "x-dead-letter-routing-key": "dead_letter",
        },
    ),
    Queue(
        "io_bound",
        exchange=default_exchange,
        routing_key="io_bound",
        queue_arguments={
            "x-dead-letter-exchange": "dlx",
            "x-dead-letter-routing-key": "dead_letter",
        },
    ),
    dead_letter_queue,
)

# Route tasks to queues by module path
TASK_ROUTES = {
    "src.tasks.cpu_intensive.*": {"queue": "cpu_intensive"},
    "src.tasks.io_bound.*": {"queue": "io_bound"},
    "src.tasks.chained.*": {"queue": "default"},
    "src.tasks.batch.*": {"queue": "default"},
}
