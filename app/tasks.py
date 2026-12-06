import asyncio
import logging
import time

import httpx

from app.storage import get_task, update_task

logger = logging.getLogger(__name__)


async def long_running_task(task_id: str, input_data: dict):
    try:
        total_steps = 10
        if not await update_task(task_id, "running", {"progress": 0, "total": total_steps}):
            return
        for step in range(1, total_steps + 1):
            await asyncio.sleep(1)
            if not await update_task(task_id, "running", {"progress": step, "total": total_steps}):
                return

        result = {
            "output": f"Processed {input_data.get('name', 'unknown')}",
            "success": True,
        }
        if not await update_task(task_id, "completed", result):
            return
        logger.info("Task %s completed successfully", task_id)
    except asyncio.CancelledError:
        logger.info("Task %s processing cancelled", task_id)
        raise
    except Exception as exc:
        logger.exception("Task %s processing failed", task_id)
        await update_task(task_id, "error", {"error": str(exc)})

    callback_url = input_data.get("callback_url")
    if callback_url:
        task = await get_task(task_id)
        if task is None:
            logger.warning("Skipping callback for expired task %s", task_id)
            return
        payload = {"task_id": task_id, "status": task["status"], "result": task["result"]}
        await send_callback(callback_url, payload)


async def send_callback(callback_url: str, payload: dict) -> bool:
    max_attempts = 3
    async with httpx.AsyncClient(timeout=5.0, trust_env=False) as client:
        for attempt in range(1, max_attempts + 1):
            try:
                response = await client.post(callback_url, json=payload)
                response.raise_for_status()
                logger.info("Callback delivered for task %s (attempt %s)", payload["task_id"], attempt)
                return True
            except httpx.HTTPError as exc:
                logger.warning(
                    "Callback failed for task %s (attempt %s/%s): %s",
                    payload["task_id"], attempt, max_attempts, exc,
                )
                if attempt < max_attempts:
                    await asyncio.sleep(attempt)

    logger.error("Callback delivery exhausted for task %s", payload["task_id"])
    return False


def sync_cpu_bound(data: dict) -> dict:
    # Имитация длительных синхронных вычислений.
    time.sleep(3)
    return {"computed": data.get("value", 0) * 2}


async def task_worker(task_queue: asyncio.Queue):
    while True:
        task_id, input_data = await task_queue.get()
        logger.info("Worker picked up task %s", task_id)
        try:
            await long_running_task(task_id, input_data)
        except Exception:
            logger.exception("Worker failed to process task %s", task_id)
        finally:
            task_queue.task_done()
