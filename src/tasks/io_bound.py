import os
import time

import requests

from src.celery_app import app
from src.tasks.base import BaseTask


@app.task(base=BaseTask, bind=True, soft_time_limit=30, time_limit=60)
def fetch_url(self, url: str) -> dict:
    """HTTP GET a URL and return status, content length, and response time."""
    start = time.monotonic()

    response = requests.get(url, timeout=10, allow_redirects=True)
    elapsed = round(time.monotonic() - start, 4)

    return {
        "url": url,
        "status_code": response.status_code,
        "content_length": len(response.content),
        "content_type": response.headers.get("Content-Type", "unknown"),
        "elapsed_seconds": elapsed,
    }


@app.task(base=BaseTask, bind=True, soft_time_limit=120, time_limit=180)
def download_file(self, url: str, destination: str) -> dict:
    """Download a file from a URL to a destination path."""
    start = time.monotonic()

    os.makedirs(os.path.dirname(destination) or ".", exist_ok=True)

    response = requests.get(url, timeout=30, stream=True)
    response.raise_for_status()

    total_bytes = 0
    with open(destination, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
            total_bytes += len(chunk)

    elapsed = round(time.monotonic() - start, 4)

    return {
        "url": url,
        "destination": destination,
        "file_size_bytes": total_bytes,
        "content_type": response.headers.get("Content-Type", "unknown"),
        "elapsed_seconds": elapsed,
    }
