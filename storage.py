import logging
from typing import Any
from uuid import uuid4


logger = logging.getLogger(__name__)

tasks_storage: dict[str, dict[str, Any]] = {}


def create_task() -> str:
    task_id = str(uuid4())
    tasks_storage[task_id] = {"status": "pending", "result": None}
    logger.info("Task %s created with status pending", task_id)
    return task_id


def update_task(task_id: str, status: str, result: Any = None):
    if task_id in tasks_storage:
        previous_status = tasks_storage[task_id]["status"]
        tasks_storage[task_id]["status"] = status
        if result is not None:
            tasks_storage[task_id]["result"] = result
        if previous_status != status:
            logger.info("Task %s status changed: %s -> %s", task_id, previous_status, status)
        else:
            logger.debug("Task %s progress updated", task_id)
    else:
        logger.warning("Cannot update unknown task %s", task_id)


def get_task(task_id: str):
    return tasks_storage.get(task_id)
