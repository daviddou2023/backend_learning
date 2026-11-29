from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.redis_client import create_redis_client
from app.routes import router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # create_redis_client() 只是创建了客户端对象，并没有真正连接 Redis。
    app.state.redis = create_redis_client()
    try:
        await app.state.redis.ping() # 在应用正式对外提供服务之前，主动验证 Redis 连接是否可用
        yield
    finally:
        await app.state.redis.aclose() # aclose() 是 redis.asyncio 提供的异步关闭方法，会关闭客户端底层的连接池。

app = FastAPI(lifespan=lifespan)
app.include_router(router) # 把 app/routes.py 中定义的 APIRouter 挂载到应用上，使其中的路由生效。
