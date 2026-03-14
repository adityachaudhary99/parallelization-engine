import pytest

from src.celery_app import app as celery_app


@pytest.fixture(scope="session", autouse=True)
def configure_celery():
    """Configure Celery for testing: eager mode, in-memory broker."""
    celery_app.conf.update(
        task_always_eager=True,
        task_eager_propagates=True,
        broker_url="memory://",
        result_backend="cache+memory://",
    )
    yield celery_app
