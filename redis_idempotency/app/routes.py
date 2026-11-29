import asyncio
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Header
from redis.asyncio import Redis
from app.schemas import TaskRequest, TaskResponse
from app.redis_client import get_redis
from app.idempotency import acquire_lock, release_lock

router = APIRouter(prefix="/lock", tags=["幂等锁"])
@router.post("/demo")
async def submit(
    data: TaskRequest,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    redis: Annotated[Redis, Depends(get_redis)],
):
    key = f"idem:lock:{idempotency_key}"
    token = await acquire_lock(redis, key)

    if token is None:
        raise HTTPException(status_code=409, detail="请求正在处理中")
    try:
        await asyncio.sleep(1)
        return TaskResponse(
            message="已经入业务处理",
            entered=True,
        )
    finally: # 确保业务成功或失败时都会尝试释放锁
        await release_lock(redis, key, token)
