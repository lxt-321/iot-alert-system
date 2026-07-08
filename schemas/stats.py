"""
schemas/stats.py - 统计类 Pydantic 模型
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class DashboardStats(BaseModel):
    """仪表盘统计数据"""
    total_devices: int
    online_devices: int
    offline_devices: int
    total_rules: int
    enabled_rules: int
    total_alerts: int
    active_alerts: int  # triggered + acknowledged 状态
    p0_alerts: int
    p1_alerts: int
    p2_alerts: int
    p3_alerts: int
