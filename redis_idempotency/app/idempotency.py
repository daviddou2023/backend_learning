import secrets

async def acquire_lock(redis, key: str, ttl: int = 10) -> str | None:
    # 生成唯一的释放锁时的身份凭证
    token = secrets.token_urlsafe(16)
    # 原子抢锁：当第一个请求写入成功拿到锁，后续重复请求写入失败被挡住
    acquired = await redis.set(key, token, nx=True, ex=ttl)
    # 返回 token，调用方拿着它进入临界区，稍后用它解锁。
    return token if acquired else None

RELEASE_LOCK_SCRIPT = """
if redis.call("get", KEYS[1]) == ARGV[1] then
    return redis.call("del", KEYS[1])
else
    return 0
end
"""
async def release_lock(redis, key: str, token: str) -> bool:
    deleted = await redis.eval(
        RELEASE_LOCK_SCRIPT,
        1, # Redis 键的数量
        key, # 锁的键
        token, # 当前请求持有锁时设置的token
    )
    return deleted == 1