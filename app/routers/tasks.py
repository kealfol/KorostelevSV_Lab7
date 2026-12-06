import asyncio
import logging
import time

from fastapi import APIRouter, BackgroundTasks, HTTPException, Request
from pydantic import BaseModel, ConfigDict, HttpUrl

from app.storage import create_task, get_task
from app.tasks import sync_cpu_bound

logger = logging.getLogger(__name__)

router = APIRouter()


class ProcessingRequest(BaseModel):
    name: str = "unknown"
    callback_url: HttpUrl | None = None

    model_config = ConfigDict(extra="allow")


def send_email(email: str, message: str):
    # Имитация отправки email: настоящая почта не отправляется.
    time.sleep(2)
    logger.info("Email sent to %s: %s", email, message)


@router.post("/notify/email", tags=["notifications"])
async def notify_email(email: str, message: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(send_email, email, message)
    return {"status": "email will be sent in background"}


@router.post("/tasks/process", tags=["long tasks"])
async def start_processing(input_data: ProcessingRequest, request: Request):
    task_id = await create_task()
    await request.app.state.task_queue.put((task_id, input_data.model_dump(mode="json")))
    logger.info("Task %s enqueued", task_id)
    return {"task_id": task_id}


@router.get("/tasks/{task_id}", tags=["long tasks"])
async def get_task_status(task_id: str):
    task = await get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.post("/tasks/compute", tags=["long tasks"])
async def compute_sync(data: dict):
    result = await asyncio.to_thread(sync_cpu_bound, data)
    return result
