"""
redis_client.py - Redis 客户端统一入口

优先使用真实 Redis，真实 Redis 不可用时自动降级到 fakeredis（纯 Python 模拟）。
无需修改任何业务代码，业务层无感知。
"""
import redis as redis_lib
import fakeredis
import yaml
from pathlib import Path

CONFIG_PATH = Path(__file__).parent / "config.yaml"
with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    config = yaml.safe_load(f)

redis_cfg = config.get("redis", {})

_redis_instance = None
_use_fake = False

def get_redis():
    """获取 Redis 客户端实例（真实或模拟）"""
    global _redis_instance, _use_fake
    if _redis_instance is not None:
        return _redis_instance

    try:
        client = redis_lib.Redis(
            host=redis_cfg.get("host", "localhost"),
            port=redis_cfg.get("port", 6379),
            db=redis_cfg.get("db", 0),
            decode_responses=True,
            socket_connect_timeout=2,
        )
        client.ping()
        _redis_instance = client
        _use_fake = False
        print("[Redis] Connected to real Redis")
        return _redis_instance
    except Exception:
        _redis_instance = fakeredis.FakeRedis(decode_responses=True)
        _use_fake = True
        print("[Redis] Real Redis unavailable, using in-memory fake (development only)")
        return _redis_instance
