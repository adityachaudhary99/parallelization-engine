import time

from celery import chain

from src.celery_app import app
from src.tasks.base import BaseTask


@app.task(base=BaseTask, bind=True)
def extract_data(self, source: str) -> dict:
    """Extract raw data from a source. Simulates reading from a file, API, or database."""
    start = time.monotonic()

    # Simulated extraction — in production, this would read from S3, a DB, an API, etc.
    raw_records = [
        {"id": i, "value": f"raw_{source}_{i}", "score": i * 1.5}
        for i in range(100)
    ]

    return {
        "stage": "extract",
        "source": source,
        "record_count": len(raw_records),
        "records": raw_records,
        "elapsed_seconds": round(time.monotonic() - start, 4),
    }


@app.task(base=BaseTask, bind=True)
def transform_data(self, extracted: dict) -> dict:
    """Transform extracted data: normalize, filter, and enrich."""
    start = time.monotonic()

    records = extracted["records"]

    # Normalize scores to 0-1 range
    max_score = max(r["score"] for r in records) if records else 1
    for record in records:
        record["normalized_score"] = round(record["score"] / max_score, 4)
        record["value"] = record["value"].upper()

    # Filter: keep only records with normalized_score > 0.5
    filtered = [r for r in records if r["normalized_score"] > 0.5]

    return {
        "stage": "transform",
        "source": extracted["source"],
        "input_count": len(records),
        "output_count": len(filtered),
        "records": filtered,
        "elapsed_seconds": round(time.monotonic() - start, 4),
    }


@app.task(base=BaseTask, bind=True)
def load_data(self, transformed: dict) -> dict:
    """Load transformed data to a destination. Simulates writing to a DB or file."""
    start = time.monotonic()

    records = transformed["records"]

    # Simulated load — in production, this would write to Postgres, S3, etc.
    loaded_ids = [r["id"] for r in records]

    return {
        "stage": "load",
        "source": transformed["source"],
        "records_loaded": len(loaded_ids),
        "loaded_ids_sample": loaded_ids[:10],
        "elapsed_seconds": round(time.monotonic() - start, 4),
        "pipeline_complete": True,
    }


def run_etl_pipeline(source: str):
    """Submit a full ETL pipeline as a Celery chain: extract → transform → load."""
    pipeline = chain(
        extract_data.s(source),
        transform_data.s(),
        load_data.s(),
    )
    return pipeline.apply_async()
