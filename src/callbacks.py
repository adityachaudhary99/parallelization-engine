import structlog
from celery.signals import task_failure, task_retry, task_success

logger = structlog.get_logger(__name__)


@task_success.connect
def on_task_success(sender=None, result=None, **kwargs):
    logger.info(
        "task_completed",
        task=sender.name,
        task_id=sender.request.id,
        result_type=type(result).__name__,
    )


@task_failure.connect
def on_task_failure(sender=None, task_id=None, exception=None, traceback=None, **kwargs):
    logger.error(
        "task_failed",
        task=sender.name,
        task_id=task_id,
        exception=str(exception),
        exception_type=type(exception).__name__,
    )


@task_retry.connect
def on_task_retry(sender=None, request=None, reason=None, **kwargs):
    logger.warning(
        "task_retrying",
        task=sender.name,
        task_id=request.id if request else None,
        reason=str(reason),
    )
