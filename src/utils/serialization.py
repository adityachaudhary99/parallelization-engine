import json
from datetime import datetime
from typing import Any


class TaskJSONEncoder(json.JSONEncoder):
    """Custom JSON encoder for task arguments and results."""

    def default(self, obj: Any) -> Any:
        if isinstance(obj, datetime):
            return obj.isoformat()
        if isinstance(obj, bytes):
            return obj.decode("utf-8", errors="replace")
        if isinstance(obj, set):
            return list(obj)
        return super().default(obj)


def serialize_task_args(args: dict) -> str:
    return json.dumps(args, cls=TaskJSONEncoder)


def deserialize_task_args(data: str) -> dict:
    return json.loads(data)
