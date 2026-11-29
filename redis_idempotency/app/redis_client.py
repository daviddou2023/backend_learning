# 异步客户端，配合 python的 async/await使用。适合高并发的web应用
import redis.asyncio as redis
from fastapi import Request

# 创建 Redis 客户端（在应用启动时调用一次，后续复用）
def create_redis_client():
    return redis.from_url(
        "redis://127.0.0.1:6379/0",
        decode_responses=True, # 让 Redis 返回的字节数据自动解码为字符串
    )

# FastAPI 的依赖注入函数，从应用状态获取 redis 客户端
def get_redis(request: Request):
    return request.app.state.redis # 从 app.state 中取出之前存入的redis客户端