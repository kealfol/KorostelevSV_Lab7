import asyncio
import time

from fastapi import APIRouter, BackgroundTasks, HTTPException

from app.storage import create_task, get_task
from app.tasks import long_running_task, sync_cpu_bound

router = APIRouter()


def send_email(email: str, message: str):
    # Имитация отправки email: настоящая почта не отправляется.
    time.sleep(2)
    print(f"Email sent to {email}: {message}", flush=True)


@router.post("/notify/email", tags=["notifications"])
async def notify_email(email: str, message: str, background_tasks: BackgroundTasks):
    background_tasks.add_task(send_email, email, message)
    return {"status": "email will be sent in background"}


@router.post("/tasks/process", tags=["long tasks"])
async def start_processing(input_data: dict, background_tasks: BackgroundTasks):
    task_id = create_task()
    background_tasks.add_task(long_running_task, task_id, input_data)
    return {"task_id": task_id}


@router.get("/tasks/{task_id}", tags=["long tasks"])
async def get_task_status(task_id: str):
    task = get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.post("/tasks/compute", tags=["long tasks"])
async def compute_sync(data: dict):
    result = await asyncio.to_thread(sync_cpu_bound, data)
    return result
