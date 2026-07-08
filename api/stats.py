"""
api/stats.py - 仪表盘统计数据 API
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
from models.device import Device
from models.alert import AlertRule, AlertRecord, AlertStatus
from schemas.stats import DashboardStats
from services.device_tracker import get_online_count

router = APIRouter(prefix="/api/stats", tags=["统计"])


@router.get("/dashboard", response_model=DashboardStats)
def dashboard_stats(db: Session = Depends(get_db)):
    total_devices = db.query(func.count(Device.id)).scalar() or 0
    online_devices = get_online_count()
    offline_devices = total_devices - online_devices

    total_rules = db.query(func.count(AlertRule.id)).scalar() or 0
    enabled_rules = db.query(func.count(AlertRule.id)).filter(AlertRule.is_enabled == True).scalar() or 0

    total_alerts = db.query(func.count(AlertRecord.id)).scalar() or 0
    active_alerts = db.query(func.count(AlertRecord.id)).filter(
        AlertRecord.alert_status.in_([AlertStatus.TRIGGERED, AlertStatus.ACKNOWLEDGED])
    ).scalar() or 0

    def count_by_level(level: str) -> int:
        return db.query(func.count(AlertRecord.id)).filter(
            AlertRecord.alert_level == level,
            AlertRecord.alert_status == AlertStatus.TRIGGERED,
        ).scalar() or 0

    return DashboardStats(
        total_devices=total_devices,
        online_devices=online_devices,
        offline_devices=offline_devices,
        total_rules=total_rules,
        enabled_rules=enabled_rules,
        total_alerts=total_alerts,
        active_alerts=active_alerts,
        p0_alerts=count_by_level("P0"),
        p1_alerts=count_by_level("P1"),
        p2_alerts=count_by_level("P2"),
        p3_alerts=count_by_level("P3"),
    )
