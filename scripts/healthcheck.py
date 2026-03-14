"""Health check script for worker containers."""

import sys


def check_health() -> bool:
    try:
        from src.celery_app import app

        # Ping the broker
        conn = app.connection()
        conn.ensure_connection(max_retries=1, timeout=5)
        conn.close()

        # Ping the result backend
        backend = app.backend
        backend.client.ping()

        return True
    except Exception:
        return False


if __name__ == "__main__":
    healthy = check_health()
    sys.exit(0 if healthy else 1)
