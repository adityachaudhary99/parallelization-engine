from celery import Celery

from src.config import get_settings
from src.logging_config import setup_logging
from src.routing import TASK_QUEUES, TASK_ROUTES

setup_logging()


def create_celery_app() -> Celery:
    settings = get_settings()

    celery_app = Celery("parallelization_engine")

    celery_app.conf.update(
        # Broker
        broker_url=settings.broker.broker_url,
        broker_connection_retry_on_startup=True,
        # Result backend
        result_backend=settings.backend.result_backend_url,
        result_expires=86400,
        result_extended=True,
        # Serialization
        task_serializer="json",
        result_serializer="json",
        accept_content=["json"],
        # Worker
        worker_concurrency=settings.celery.worker_concurrency,
        worker_prefetch_multiplier=settings.celery.worker_prefetch_multiplier,
        worker_max_tasks_per_child=1000,
        # Task execution
        task_soft_time_limit=settings.celery.task_soft_time_limit,
        task_time_limit=settings.celery.task_time_limit,
        task_acks_late=True,
        task_reject_on_worker_lost=True,
        # Retry defaults
        task_default_retry_delay=60,
        # Routing
        task_default_queue="default",
        task_queues=TASK_QUEUES,
        task_routes=TASK_ROUTES,
        # Misc
        timezone="UTC",
        enable_utc=True,
        worker_hijack_root_logger=False,
    )

    celery_app.conf.include = [
        "src.tasks.cpu_intensive",
        "src.tasks.io_bound",
        "src.tasks.chained",
        "src.tasks.batch",
    ]

    # Import callbacks to register signal handlers
    import src.callbacks  # noqa: F401

    return celery_app


app = create_celery_app()
