import asyncio
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.storage import get_task

logger = logging.getLogger(__name__)

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/task/{task_id}")
async def websocket_task_status(websocket: WebSocket, task_id: str):
    await websocket.accept()
    logger.info("WebSocket connected for task %s", task_id)
    try:
        while True:
            task = await get_task(task_id)
            if task is None:
                logger.warning("WebSocket requested unknown task %s", task_id)
                await websocket.send_json({"error": "Task not found"})
                break

            await websocket.send_json(task)
            if task["status"] in ("completed", "error"):
                break
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected for task %s", task_id)
    except Exception:
        logger.exception("WebSocket failed for task %s", task_id)
        raise
    else:
        await websocket.close()
    finally:
        logger.info("WebSocket closed for task %s", task_id)
