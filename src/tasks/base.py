import structlog
from celery import Task

from src.config import get_settings

logger = structlog.get_logger(__name__)


class BaseTask(Task):
    """Base task with production defaults: retries, exponential backoff, timeouts."""

    abstract = True
    autoretry_for = (Exception,)
    retry_backoff = True
    retry_backoff_max = 600
    retry_jitter = True
    max_retries = get_settings().celery.task_max_retries
    acks_late = True
    reject_on_worker_lost = True
    track_started = True

    def on_failure(self, exc, task_id, args, kwargs, einfo):
        logger.error(
            "task_permanently_failed",
            task=self.name,
            task_id=task_id,
            args=args,
            exception=str(exc),
        )
        super().on_failure(exc, task_id, args, kwargs, einfo)

    def on_retry(self, exc, task_id, args, kwargs, einfo):
        logger.warning(
            "task_retry_attempt",
            task=self.name,
            task_id=task_id,
            retries=self.request.retries,
            exception=str(exc),
        )
        super().on_retry(exc, task_id, args, kwargs, einfo)

    def on_success(self, retval, task_id, args, kwargs):
        logger.info(
            "task_succeeded",
            task=self.name,
            task_id=task_id,
        )
        super().on_success(retval, task_id, args, kwargs)
