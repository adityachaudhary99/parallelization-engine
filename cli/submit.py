import argparse
import json
import sys

from cli.from_file import submit_from_file
from cli.status import check_batch_status, check_task_status
from src.celery_app import app


def submit_task(task_name: str, args: dict, queue: str | None = None):
    """Submit a single task by its dotted name."""
    options = {}
    if queue:
        options["queue"] = queue

    result = app.send_task(task_name, kwargs=args, **options)
    print(f"Task submitted: {task_name}")
    print(f"Task ID: {result.id}")
    print(f"Queue: {queue or 'default (auto-routed)'}")
    return result


def main():
    parser = argparse.ArgumentParser(
        description="Parallelization Engine CLI — Submit and monitor distributed tasks",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # --- task subcommand ---
    task_parser = subparsers.add_parser("task", help="Submit a single task")
    task_parser.add_argument(
        "task_name",
        help="Dotted task name (e.g., src.tasks.cpu_intensive.prime_sieve)",
    )
    task_parser.add_argument(
        "--args", default="{}",
        help='Task arguments as JSON (e.g., \'{"limit": 100000}\')',
    )
    task_parser.add_argument("--queue", default=None, help="Override queue routing")

    # --- file subcommand ---
    file_parser = subparsers.add_parser("file", help="Submit tasks from a CSV/JSON file")
    file_parser.add_argument("filepath", help="Path to CSV or JSON file")
    file_parser.add_argument("--task", required=True, help="Task name to run for each row/item")
    file_parser.add_argument(
        "--batch-size", type=int, default=100, help="Rows per batch (default: 100)",
    )

    # --- status subcommand ---
    status_parser = subparsers.add_parser("status", help="Check task status")
    status_parser.add_argument("task_id", help="Task ID to check")
    status_parser.add_argument("--wait", action="store_true", help="Wait for completion")

    # --- batch-status subcommand ---
    batch_parser = subparsers.add_parser("batch-status", help="Check batch/group status")
    batch_parser.add_argument("group_id", help="Group ID to check")

    args = parser.parse_args()

    if args.command == "task":
        try:
            task_args = json.loads(args.args)
        except json.JSONDecodeError as e:
            print(f"Invalid JSON for --args: {e}", file=sys.stderr)
            sys.exit(1)
        submit_task(args.task_name, task_args, args.queue)

    elif args.command == "file":
        submit_from_file(args.filepath, args.task, args.batch_size)

    elif args.command == "status":
        check_task_status(args.task_id, wait=args.wait)

    elif args.command == "batch-status":
        check_batch_status(args.group_id)


if __name__ == "__main__":
    main()
