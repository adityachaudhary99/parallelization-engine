import csv
import json
import math

from celery import group

from src.celery_app import app


def submit_from_file(filepath: str, task_name: str, batch_size: int = 100):
    """Read a CSV/JSON file and submit each row/item as a task."""
    if filepath.endswith(".json"):
        with open(filepath, "r", encoding="utf-8") as f:
            items = json.load(f)
        if not isinstance(items, list):
            items = [items]
    elif filepath.endswith(".csv"):
        with open(filepath, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            items = list(reader)
    else:
        print(f"Unsupported file format: {filepath}")
        print("Supported: .json, .csv")
        return

    total = len(items)
    num_batches = math.ceil(total / batch_size)

    print(f"File: {filepath}")
    print(f"Task: {task_name}")
    print(f"Total items: {total}")
    print(f"Batch size: {batch_size}")
    print(f"Batches: {num_batches}")
    print()

    task_ids = []
    for i in range(num_batches):
        start = i * batch_size
        end = min(start + batch_size, total)
        batch = items[start:end]

        # Submit each item in the batch as an individual task
        batch_group = group(
            app.signature(task_name, kwargs=item if isinstance(item, dict) else {"item": item})
            for item in batch
        )
        result = batch_group.apply_async()
        task_ids.append(result.id)

        batch_num = i + 1
        print(f"  Batch {batch_num}/{num_batches}: {len(batch)} tasks (ID: {result.id})")

    print()
    print(f"All {total} tasks submitted in {num_batches} groups.")
    print("Group IDs:")
    for gid in task_ids:
        print(f"  {gid}")
