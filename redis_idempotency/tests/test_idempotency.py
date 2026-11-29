import asyncio
import pytest
from app.redis_client import create_redis_client
from httpx import AsyncClient, ASGITransport # httpx 提供的异步 HTTP 客户端
import pytest_asyncio
from app.main import app

# 设置固定幂等键，两个并发请求共用它
headers = {
    "Idempotency-Key": "same-operation-001"
}

body = {
    "task_name": "demo"
}

# 这个 fixture 为每个测试函数准备一个可用的 HTTP客户端
@pytest_asyncio.fixture
async def client():
    redis_client = create_redis_client()
    try:
        # 如果redis不可用，测试立刻给出失败
        await redis_client.ping()
        app.state.redis = redis_client # fixture 手动把 Redis客户端塞入 app.state.redis

        async with AsyncClient(
            transport=ASGITransport(app=app), # 让httpx不需要启动真实HTTP服务器
            base_url="http://test",
        ) as test_client:
            yield test_client # 把客户端交给测试函数使用
    finally:
        await redis_client.aclose() # 无论测试成败，都关闭 Redis客户端

# 测试一：同一个幂等键只允许一个请求进入
@pytest.mark.asyncio
async def test_same_key_only_one_enters(client: AsyncClient):
    redis_client = app.state.redis
    key = "idem:lock:same-operation-001"
    await redis_client.delete(key) # 删除可能残留的锁键
    try: 
        # asyncio.gather 同时发起两个 POST 请求，模拟触发幂等场景
        responses = await asyncio.gather(
            client.post("/lock/demo", headers=headers, json=body),
            client.post("/lock/demo", headers=headers, json=body),
        )

        # 预测状态码一个是200一个是409（并发更新冲突）
        assert sorted(r.status_code for r in responses) == [200, 409]
        # 业务语义层同时校验
        assert sum(
            # 表示请求成功且确实进入了业务逻辑
            r.status_code == 200 and r.json()["entered"] is True
            for r in responses
        ) == 1
    finally:
        await redis_client.delete(key) # 测试结束后删除锁键


# 测试二：缺少幂等键返回422
@pytest.mark.asyncio
async def test_missing_idempotency_key_returns_422(client: AsyncClient):
    # 故意不传 headers，模拟缺少 Idempotency-Key场景
    response = await client.post(
        "/lock/demo",
        json=body,
    )
    # FastAPI 在请求参数校验失败时返回的标准状态码
    assert response.status_code == 422

    detail = response.json()["detail"]
    # 表示只要有一条错误是关于 Idempotency-Key 的就算通过
    assert any(
        error["loc"][-1] == "Idempotency-Key"
        for error in detail
    )


