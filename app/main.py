import asyncio
import logging
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI

from app.config import settings
from app.routers import tasks_router, websocket_router
from app.storage import close_storage, init_storage
from app.tasks import task_worker

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    await init_storage()
    task_queue = asyncio.Queue()
    app.state.task_queue = task_queue
    worker = asyncio.create_task(task_worker(task_queue))
    logger.info("Task queue worker started")
    try:
        yield
    finally:
        try:
            worker.cancel()
            with suppress(asyncio.CancelledError):
                await worker
            logger.info("Task queue worker stopped")
        finally:
            await close_storage()


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(tasks_router)
app.include_router(websocket_router)


@app.get("/")
async def root():
    return {"message": "Hello, Async FastAPI!"}
