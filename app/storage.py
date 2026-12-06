import json
import logging
from typing import Any
from uuid import uuid4

from redis.asyncio import Redis

from app.config import settings

logger = logging.getLogger(__name__)
_redis: Redis | None = None


async def init_storage():
    global _redis
    client = Redis.from_url(
        settings.redis_url,
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=5,
    )
    try:
        await client.ping()
    except Exception:
        await client.aclose()
        logger.exception("Cannot connect to Redis; start Redis before the application")
        raise
    _redis = client
    logger.info("Redis task storage connected (TTL %s seconds)", settings.task_ttl_seconds)


async def close_storage():
    global _redis
    if _redis is not None:
        await _redis.aclose()
        _redis = None
        logger.info("Redis task storage closed")


def _client() -> Redis:
    if _redis is None:
        raise RuntimeError("Redis storage is not initialized")
    return _redis


def task_key(task_id: str) -> str:
    return f"{settings.redis_key_prefix}{task_id}"


async def create_task() -> str:
    task_id = str(uuid4())
    task = {"status": "pending", "result": None}
    await _client().set(
        task_key(task_id), json.dumps(task), ex=settings.task_ttl_seconds,
    )
    logger.info("Task %s created with status pending", task_id)
    return task_id


async def update_task(task_id: str, status: str, result: Any = None) -> bool:
    task = await get_task(task_id)
    if task is None:
        logger.warning("Cannot update unknown or expired task %s", task_id)
        return False

    previous_status = task["status"]
    task["status"] = status
    if result is not None:
        task["result"] = result
    # XX prevents recreating an expired key; KEEPTTL preserves its original expiry.
    saved = await _client().set(
        task_key(task_id), json.dumps(task), xx=True, keepttl=True,
    )
    if not saved:
        logger.warning("Task %s expired during update", task_id)
        return False
    if previous_status != status:
        logger.info("Task %s status changed: %s -> %s", task_id, previous_status, status)
    else:
        logger.debug("Task %s progress updated", task_id)
    return True


async def get_task(task_id: str) -> dict[str, Any] | None:
    raw = await _client().get(task_key(task_id))
    return json.loads(raw) if raw is not None else None
