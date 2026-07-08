"""
api/alerts.py - 告警规则与告警记录 API
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_
from datetime import datetime

from database import get_db
from models.alert import AlertRule, AlertRecord, AlertLevel, AlertStatus
from schemas.alert import (
    AlertRuleCreateRequest, AlertRuleResponse, AlertRuleUpdateRequest,
    AlertRecordResponse, AlertRecordListResponse,
    AlertAcknowledgeRequest, AlertResolveRequest,
)
from typing import Optional, Literal

router = APIRouter(prefix="/api/alerts", tags=["告警管理"])


# ── 告警规则 ────────────────────────────────────────────
@router.post("/rules", response_model=AlertRuleResponse)
def create_rule(body: AlertRuleCreateRequest, db: Session = Depends(get_db)):
    rule = AlertRule(
        rule_name=body.rule_name,
        target_device_code=body.target_device_code,
        metric=body.metric,
        operator=body.operator,
        threshold=body.threshold,
        alert_level=body.alert_level,
        cooldown_seconds=body.cooldown_seconds,
        is_global=(body.target_device_code is None),
    )
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule


@router.get("/rules", response_model=list[AlertRuleResponse])
def list_rules(is_enabled: Optional[bool] = None, db: Session = Depends(get_db)):
    query = db.query(AlertRule)
    if is_enabled is not None:
        query = query.filter(AlertRule.is_enabled == is_enabled)
    rules = query.order_by(desc(AlertRule.created_at)).all()
    return rules


@router.get("/rules/{rule_id}", response_model=AlertRuleResponse)
def get_rule(rule_id: int, db: Session = Depends(get_db)):
    rule = db.query(AlertRule).filter(AlertRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="规则不存在")
    return rule


@router.put("/rules/{rule_id}", response_model=AlertRuleResponse)
def update_rule(rule_id: int, body: AlertRuleUpdateRequest, db: Session = Depends(get_db)):
    rule = db.query(AlertRule).filter(AlertRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="规则不存在")

    for field, value in body.model_dump(exclude_none=True).items():
        setattr(rule, field, value)
    rule.updated_at = datetime.now()
    db.commit()
    db.refresh(rule)
    return rule


@router.delete("/rules/{rule_id}")
def delete_rule(rule_id: int, db: Session = Depends(get_db)):
    rule = db.query(AlertRule).filter(AlertRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="规则不存在")
    db.delete(rule)
    db.commit()
    return {"code": 200, "message": "删除成功"}


# ── 告警记录 ────────────────────────────────────────────
@router.get("/records", response_model=AlertRecordListResponse)
def list_alerts(
    device_code: Optional[str] = None,
    alert_level: Optional[str] = None,
    alert_status: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
):
    query = db.query(AlertRecord)
    if device_code:
        query = query.filter(AlertRecord.device_code == device_code)
    if alert_level:
        query = query.filter(AlertRecord.alert_level == alert_level)
    if alert_status:
        query = query.filter(AlertRecord.alert_status == alert_status)

    total = query.count()
    records = query.order_by(desc(AlertRecord.created_at)).offset((page - 1) * page_size).limit(page_size).all()
    return AlertRecordListResponse(total=total, records=records)


@router.get("/records/{record_id}", response_model=AlertRecordResponse)
def get_alert(record_id: int, db: Session = Depends(get_db)):
    record = db.query(AlertRecord).filter(AlertRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="告警记录不存在")
    return record


# ── 告警确认 ────────────────────────────────────────────
@router.post("/records/{record_id}/acknowledge")
def acknowledge_alert(record_id: int, body: AlertAcknowledgeRequest, db: Session = Depends(get_db)):
    record = db.query(AlertRecord).filter(AlertRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="告警记录不存在")
    if record.alert_status != AlertStatus.TRIGGERED:
        raise HTTPException(status_code=400, detail="只有TRIGGERED状态才能确认")
    record.alert_status = AlertStatus.ACKNOWLEDGED
    record.acknowledged_at = datetime.now()
    record.acknowledged_by = body.acknowledged_by
    db.commit()
    return {"code": 200, "message": "告警已确认"}


# ── 告警解决 ────────────────────────────────────────────
@router.post("/records/{record_id}/resolve")
def resolve_alert(record_id: int, body: AlertResolveRequest, db: Session = Depends(get_db)):
    record = db.query(AlertRecord).filter(AlertRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="告警记录不存在")
    record.alert_status = AlertStatus.RESOLVED
    record.resolved_at = datetime.now()
    record.resolved_by = body.resolved_by
    record.resolution_note = body.resolution_note
    db.commit()
    return {"code": 200, "message": "告警已解决"}
