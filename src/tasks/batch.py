import csv
import json
import math
import time

from celery import chord, group

from src.celery_app import app
from src.tasks.base import BaseTask


@app.task(base=BaseTask, bind=True)
def process_row(self, row: dict) -> dict:
    """Process a single data row: validate, clean, and enrich."""
    start = time.monotonic()

    processed = {}
    for key, value in row.items():
        # Strip whitespace from strings
        if isinstance(value, str):
            value = value.strip()
        processed[key] = value

    processed["_processed"] = True
    processed["_elapsed"] = round(time.monotonic() - start, 6)
    return processed


@app.task(base=BaseTask, bind=True)
def process_batch(self, rows: list[dict]) -> dict:
    """Process a batch of rows, returning success/failure counts."""
    start = time.monotonic()

    results = {"success": 0, "failed": 0, "errors": []}

    for i, row in enumerate(rows):
        try:
            for key, value in row.items():
                if isinstance(value, str):
                    row[key] = value.strip()
            results["success"] += 1
        except Exception as e:
            results["failed"] += 1
            results["errors"].append({"row_index": i, "error": str(e)})

    results["total"] = len(rows)
    results["elapsed_seconds"] = round(time.monotonic() - start, 4)
    return results


@app.task(base=BaseTask, bind=True)
def aggregate_results(self, batch_results: list[dict]) -> dict:
    """Chord callback: aggregate results from parallel batch processing."""
    total_success = sum(r["success"] for r in batch_results)
    total_failed = sum(r["failed"] for r in batch_results)
    total_rows = sum(r["total"] for r in batch_results)
    total_time = sum(r["elapsed_seconds"] for r in batch_results)

    all_errors = []
    for r in batch_results:
        all_errors.extend(r.get("errors", []))

    return {
        "batches_processed": len(batch_results),
        "total_rows": total_rows,
        "total_success": total_success,
        "total_failed": total_failed,
        "total_processing_time": round(total_time, 4),
        "error_count": len(all_errors),
        "errors": all_errors[:20],  # First 20 errors for inspection
    }


def submit_batch_from_file(filepath: str, batch_size: int = 100):
    """Read a CSV/JSON file, chunk into batches, and submit as a chord."""
    if filepath.endswith(".json"):
        with open(filepath, "r", encoding="utf-8") as f:
            rows = json.load(f)
    elif filepath.endswith(".csv"):
        with open(filepath, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
    else:
        raise ValueError(f"Unsupported file format: {filepath}")

    # Chunk rows into batches
    num_batches = math.ceil(len(rows) / batch_size)
    chunks = [rows[i * batch_size : (i + 1) * batch_size] for i in range(num_batches)]

    # Submit as a chord: process all batches in parallel, then aggregate
    workflow = chord(
        group(process_batch.s(chunk) for chunk in chunks),
        aggregate_results.s(),
    )
    return workflow.apply_async()
