import sys

from celery.result import AsyncResult, GroupResult

from src.celery_app import app


def check_task_status(task_id: str, wait: bool = False):
    """Check the status of a single task."""
    result = AsyncResult(task_id, app=app)

    if wait:
        print(f"Waiting for task {task_id}...")
        try:
            value = result.get(timeout=600)
            print("Status: SUCCESS")
            print(f"Result: {value}")
        except Exception as e:
            print("Status: FAILURE")
            print(f"Error: {e}")
        return

    print(f"Task ID: {task_id}")
    print(f"Status: {result.status}")

    if result.ready():
        if result.successful():
            print(f"Result: {result.result}")
        else:
            print(f"Error: {result.result}")
            if result.traceback:
                print(f"Traceback:\n{result.traceback}")
    else:
        print("Task is still running...")


def check_batch_status(group_id: str):
    """Check the status of a batch/group of tasks."""
    result = GroupResult.restore(group_id, app=app)

    if result is None:
        print(f"Group {group_id} not found. It may have expired or the ID is incorrect.")
        sys.exit(1)

    total = len(result)
    completed = result.completed_count()
    failed = sum(1 for r in result if r.failed())
    pending = total - completed

    print(f"Group ID: {group_id}")
    print(f"Total tasks: {total}")
    print(f"Completed: {completed}")
    print(f"Failed: {failed}")
    print(f"Pending: {pending}")
    print(f"Progress: {completed}/{total} ({round(completed / total * 100, 1)}%)")

    if result.ready():
        print("\nAll tasks complete.")
