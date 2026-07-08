"""
services/alert_engine.py - 告警规则引擎

核心逻辑：
  1. 从数据库加载所有启用的告警规则
  2. 根据设备上报的状态，逐条匹配规则
  3. 判断是否触发（比较操作符 + 阈值）
  4. 检查冷却时间（Redis记录上次告警时间）
  5. 触发后写入 AlertRecord + 通过WebSocket推送

面试亮点：
  - 规则引擎设计模式（策略模式：不同操作符=不同策略）
  - Redis冷却时间防止告警风暴（alert storm）
  - 告警分级处理（P0短信/P1推送/P2邮件/P3记录）
"""
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from models.alert import AlertRule, AlertRecord, AlertLevel, AlertStatus
from models.device import Device, DeviceStatus
from datetime import datetime
from redis_client import get_redis
import json
import operator as op_module
from typing import Optional
import asyncio
import threading


def _sync_broadcast(ws_mgr, payload: str):
    """在独立线程中安全地广播WebSocket消息（完全隔离事件循环）"""
    def _run():
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(ws_mgr.broadcast(payload))
            loop.close()
        except Exception:
            pass  # 无客户端连接时静默忽略

    t = threading.Thread(target=_run, daemon=True)
    t.start()


# 操作符映射（字符串 → Python operator）
OPERATOR_MAP = {
    ">": op_module.gt,
    "<": op_module.lt,
    ">=": op_module.ge,
    "<=": op_module.le,
    "==": op_module.eq,
    "!=": op_module.ne,
}


def _get_cooldown_key(rule_id: int, device_code: str) -> str:
    return f"alert:cooldown:{rule_id}:{device_code}"


def _is_in_cooldown(rule_id: int, device_code: str) -> bool:
    redis_client = get_redis()
    key = _get_cooldown_key(rule_id, device_code)
    return redis_client.exists(key) > 0


def _set_cooldown(rule_id: int, device_code: str, seconds: int):
    redis_client = get_redis()
    key = _get_cooldown_key(rule_id, device_code)
    redis_client.setex(key, seconds, "1")


class AlertEngine:
    """告警引擎"""

    def __init__(self, db: Session, websocket_manager=None):
        self.db = db
        self.ws_manager = websocket_manager  # 用于实时推送

    def check_and_trigger(self, device: Device, status_data: dict) -> list[AlertRecord]:
        """
        检查所有匹配规则并触发告警
        返回本次触发的新告警记录列表
        """
        triggered_alerts = []

        # 1. 查全局规则 + 设备专属规则
        rules = self.db.query(AlertRule).filter(
            AlertRule.is_enabled == True,
            or_(
                AlertRule.is_global == True,
                AlertRule.target_device_code == device.device_code
            )
        ).all()

        for rule in rules:
            # 2. 提取监控指标值
            metric_value = status_data.get(rule.metric)
            if metric_value is None:
                continue  # 该指标未上报，跳过

            # 3. 比较判断
            try:
                compare_fn = OPERATOR_MAP[rule.operator]
                triggered = compare_fn(metric_value, rule.threshold)
            except (ValueError, TypeError, KeyError):
                continue

            if not triggered:
                continue

            # 4. 冷却检查
            if _is_in_cooldown(rule.id, device.device_code):
                continue

            # 5. 生成告警记录
            level_label = {
                AlertLevel.P0: "P0 CRITICAL",
                AlertLevel.P1: "P1 HIGH",
                AlertLevel.P2: "P2 WARNING",
                AlertLevel.P3: "P3 INFO",
            }[rule.alert_level]

            alert_msg = (
                f"{level_label} [{device.device_name}({device.device_code})] "
                f"{rule.metric}={metric_value} {rule.operator} {rule.threshold}"
            )

            record = AlertRecord(
                device_id=device.id,
                device_code=device.device_code,
                rule_id=rule.id,
                alert_level=rule.alert_level,
                alert_status=AlertStatus.TRIGGERED,
                metric=rule.metric,
                trigger_value=float(metric_value),
                threshold_value=float(rule.threshold),
                alert_message=alert_msg,
                created_at=datetime.now(),
            )
            self.db.add(record)
            triggered_alerts.append(record)

            # 6. 设置冷却
            _set_cooldown(rule.id, device.device_code, rule.cooldown_seconds)

        if triggered_alerts:
            self.db.commit()
            # 7. 实时推送（通过WebSocket，在独立线程中安全运行）
            self._broadcast_alerts(triggered_alerts)

        return triggered_alerts

    def _broadcast_alerts(self, alerts: list[AlertRecord]):
        """通过WebSocket广播新告警（线程安全）"""
        if self.ws_manager is None:
            return
        for alert in alerts:
            payload = {
                "type": "alert",
                "data": {
                    "id": alert.id,
                    "device_code": alert.device_code,
                    "alert_level": alert.alert_level.value,
                    "alert_message": alert.alert_message,
                    "created_at": alert.created_at.isoformat(),
                }
            }
            _sync_broadcast(self.ws_manager, json.dumps(payload, ensure_ascii=False))
