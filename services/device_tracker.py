"""
services/device_tracker.py - 设备在线状态追踪器

设计思路：
  - 设备在线状态存储在 Redis（高性能 + TTL自动过期）
  - 心跳接口更新TTL，在线超时则自动判定为离线
  - 数据库 last_seen_at 作为持久化记录（审计用）
  - 面试亮点：Redis TTL + 心跳机制，是物联网设备管理经典设计
"""
from redis_client import get_redis
from datetime import datetime

DEVICE_ONLINE_TTL = 60  # 秒：60秒内有心跳则在线


def _online_key(device_code: str) -> str:
    return f"device:online:{device_code}"


def record_heartbeat(device_code: str):
    """心跳：刷新在线状态TTL"""
    r = get_redis()
    r.setex(_online_key(device_code), DEVICE_ONLINE_TTL, datetime.now().isoformat())


def is_device_online(device_code: str) -> bool:
    """判断设备是否在线"""
    r = get_redis()
    return r.exists(_online_key(device_code)) > 0


def get_online_count() -> int:
    """获取当前在线设备数"""
    r = get_redis()
    keys = r.keys("device:online:*")
    return len(keys)


def set_offline(device_code: str):
    """手动设置设备离线"""
    r = get_redis()
    r.delete(_online_key(device_code))
