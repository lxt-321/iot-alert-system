"""
schemas/alert.py - 告警相关 Pydantic 模型
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Literal
from models.alert import AlertLevel, AlertStatus


# ── 告警规则 ────────────────────────────────────────────
class AlertRuleCreateRequest(BaseModel):
    rule_name: str = Field(..., min_length=1, max_length=128)
    target_device_code: Optional[str] = Field(None, max_length=64, description="空=对所有设备生效")
    metric: Literal[
        "temperature", "humidity", "voltage",
        "signal_strength", "cpu_usage", "memory_usage"
    ] = Field(..., description="监控指标")
    operator: Literal[">", "<", ">=", "<=", "==", "!="] = Field(..., description="比较操作符")
    threshold: float = Field(..., description="触发阈值")
    alert_level: AlertLevel = Field(..., description="告警级别 P0/P1/P2/P3")
    cooldown_seconds: int = Field(default=300, ge=0, le=86400, description="冷却时间(秒)")


class AlertRuleResponse(BaseModel):
    id: int
    rule_name: str
    target_device_code: Optional[str]
    metric: str
    operator: str
    threshold: float
    alert_level: str
    is_enabled: bool
    cooldown_seconds: int
    created_at: datetime

    class Config:
        from_attributes = True


class AlertRuleUpdateRequest(BaseModel):
    rule_name: Optional[str] = None
    metric: Optional[str] = None
    operator: Optional[str] = None
    threshold: Optional[float] = None
    alert_level: Optional[AlertLevel] = None
    is_enabled: Optional[bool] = None
    cooldown_seconds: Optional[int] = None


# ── 告警记录 ────────────────────────────────────────────
class AlertRecordResponse(BaseModel):
    id: int
    device_id: int
    device_code: str
    alert_level: str
    alert_status: str
    metric: str
    trigger_value: float
    threshold_value: float
    alert_message: str
    acknowledged_at: Optional[datetime]
    acknowledged_by: Optional[str]
    resolved_at: Optional[datetime]
    resolved_by: Optional[str]
    resolution_note: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class AlertRecordListResponse(BaseModel):
    total: int
    records: list[AlertRecordResponse]


# ── 告警确认/解决 ────────────────────────────────────────
class AlertAcknowledgeRequest(BaseModel):
    acknowledged_by: str = Field(..., min_length=1, max_length=128, description="确认人")


class AlertResolveRequest(BaseModel):
    resolved_by: str = Field(..., min_length=1, max_length=128, description="解决人")
    resolution_note: Optional[str] = Field(None, description="处理备注")
