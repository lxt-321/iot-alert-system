"""
api/devices.py - 设备管理相关 API

路由设计：
  POST   /api/devices/register        - 设备注册（获取Token）
  GET    /api/devices                 - 查询所有设备
  GET    /api/devices/{device_code}  - 查询单个设备
  PUT    /api/devices/{device_code}  - 更新设备信息
  DELETE /api/devices/{device_code}  - 删除设备
  POST   /api/devices/status/report  - 设备状态上报
  POST   /api/devices/heartbeat      - 设备心跳
"""
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from sqlalchemy import or_
from datetime import datetime, timedelta
from typing import Optional
from jose import jwt, JWTError
import yaml
from pathlib import Path

from database import get_db
from models.device import Device, DeviceStatus
from schemas.device import (
    DeviceRegisterRequest, DeviceRegisterResponse,
    DeviceStatusReportRequest, DeviceStatusReportResponse,
    DeviceResponse, DeviceListResponse, DeviceStatusResponse,
)
from services.alert_engine import AlertEngine
from services.device_tracker import record_heartbeat, is_device_online
from websocket_manager import ws_manager

router = APIRouter(prefix="/api/devices", tags=["设备管理"])

CONFIG_PATH = Path(__file__).parent.parent / "config.yaml"
with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    sec = yaml.safe_load(f)["security"]

SECRET_KEY = sec["secret_key"]
ALGORITHM = "HS256"


def _decode_device_token(authorization: str) -> dict:
    """从Header中解析设备Token"""
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token格式错误")
    token = authorization[7:]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Token无效或已过期")


# ── 设备注册 ────────────────────────────────────────────
@router.post("/register", response_model=DeviceRegisterResponse)
def register_device(body: DeviceRegisterRequest, db: Session = Depends(get_db)):
    """设备注册接口（实际生产环境应仅开放给受信任网络）"""
    # 检查编码是否已存在
    existing = db.query(Device).filter(Device.device_code == body.device_code).first()
    if existing:
        raise HTTPException(status_code=409, detail=f"设备编码 {body.device_code} 已存在")

    expire_hours = sec.get("token_expire_hours", 720)
    expire_at = datetime.now() + timedelta(hours=expire_hours)

    # 生成JWT Token（Payload含device_code和device_id）
    token_payload = {
        "device_code": body.device_code,
        "device_type": body.device_type,
        "exp": expire_at,
    }
    token = jwt.encode(token_payload, SECRET_KEY, algorithm=ALGORITHM)

    device = Device(
        device_code=body.device_code,
        device_name=body.device_name,
        device_type=body.device_type,
        location=body.location,
        description=body.description,
        token=token,  # 存储最新Token
        token_expire_at=expire_at,
        is_active=True,
    )
    db.add(device)
    db.commit()
    db.refresh(device)

    return DeviceRegisterResponse(
        device_id=device.id,
        device_code=device.device_code,
        device_name=device.device_name,
        token=token,
        token_expire_hours=expire_hours,
        message="注册成功，请妥善保管Token",
    )


# ── 查询设备列表 ────────────────────────────────────────
@router.get("", response_model=DeviceListResponse)
def list_devices(
    device_type: Optional[str] = None,
    is_active: Optional[bool] = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
):
    query = db.query(Device)
    if device_type:
        query = query.filter(Device.device_type == device_type)
    if is_active is not None:
        query = query.filter(Device.is_active == is_active)

    total = query.count()
    devices = query.offset((page - 1) * page_size).limit(page_size).all()

    return DeviceListResponse(
        total=total,
        devices=[
            DeviceResponse(
                id=d.id,
                device_code=d.device_code,
                device_name=d.device_name,
                device_type=d.device_type,
                location=d.location,
                description=d.description,
                is_active=d.is_active,
                is_online=is_device_online(d.device_code),
                last_seen_at=d.last_seen_at,
                created_at=d.created_at,
            )
            for d in devices
        ],
    )


# ── 查询单个设备 ────────────────────────────────────────
@router.get("/{device_code}", response_model=DeviceStatusResponse)
def get_device(device_code: str, db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.device_code == device_code).first()
    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")

    status = device.latest_status
    return DeviceStatusResponse(
        device_code=device.device_code,
        device_name=device.device_name,
        device_type=device.device_type,
        is_online=is_device_online(device.device_code),
        last_seen_at=device.last_seen_at,
        temperature=status.temperature if status else None,
        humidity=status.humidity if status else None,
        voltage=status.voltage if status else None,
        signal_strength=status.signal_strength if status else None,
        cpu_usage=status.cpu_usage if status else None,
        memory_usage=status.memory_usage if status else None,
        reported_at=status.reported_at if status else None,
    )


# ── 更新设备 ────────────────────────────────────────────
@router.put("/{device_code}")
def update_device(
    device_code: str,
    device_name: Optional[str] = None,
    location: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db),
):
    device = db.query(Device).filter(Device.device_code == device_code).first()
    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")

    if device_name is not None:
        device.device_name = device_name
    if location is not None:
        device.location = location
    if is_active is not None:
        device.is_active = is_active
    device.updated_at = datetime.now()
    db.commit()
    return {"code": 200, "message": "更新成功"}


# ── 删除设备 ────────────────────────────────────────────
@router.delete("/{device_code}")
def delete_device(device_code: str, db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.device_code == device_code).first()
    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")
    db.delete(device)
    db.commit()
    return {"code": 200, "message": "删除成功"}


# ── 设备状态上报（需Token认证）─────────────────────────────
@router.post("/status/report", response_model=DeviceStatusReportResponse)
def report_status(
    body: DeviceStatusReportRequest,
    authorization: str = Header(...),
    db: Session = Depends(get_db),
):
    payload = _decode_device_token(authorization)
    device_code = payload["device_code"]

    device = db.query(Device).filter(Device.device_code == device_code).first()
    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")
    if not device.is_active:
        raise HTTPException(status_code=403, detail="设备已被禁用")

    # 更新/写入最新状态
    status = device.latest_status
    if status is None:
        status = DeviceStatus(device_id=device.id)
        db.add(status)

    for field in ["temperature", "humidity", "voltage", "signal_strength", "cpu_usage", "memory_usage"]:
        value = getattr(body, field, None)
        if value is not None:
            setattr(status, field, value)

    status.reported_at = datetime.now()
    status.extra_data = body.extra_data
    status.ip_address = None  # 可从request中提取

    # 更新设备最后活跃时间
    device.last_seen_at = datetime.now()
    db.commit()

    # 刷新心跳
    record_heartbeat(device_code)

    # 触发告警引擎检查
    alert_engine = AlertEngine(db, ws_manager)
    status_data = body.model_dump(exclude_none=True)
    alerts = alert_engine.check_and_trigger(device, status_data)

    return DeviceStatusReportResponse(
        code=200,
        message="状态上报成功",
        alerts_triggered=len(alerts),
    )


# ── 设备心跳 ────────────────────────────────────────────
@router.post("/heartbeat")
def heartbeat(authorization: str = Header(...), db: Session = Depends(get_db)):
    payload = _decode_device_token(authorization)
    device_code = payload["device_code"]

    device = db.query(Device).filter(Device.device_code == device_code).first()
    if not device:
        raise HTTPException(status_code=404, detail="设备不存在")

    record_heartbeat(device_code)
    device.last_seen_at = datetime.now()
    db.commit()

    # 通过WebSocket广播设备上线事件（独立线程，安全）
    from services.alert_engine import _sync_broadcast
    import json
    _sync_broadcast(ws_manager, json.dumps({
        "type": "device_online",
        "device_code": device_code,
        "timestamp": datetime.now().isoformat(),
    }, ensure_ascii=False))

    return {"code": 200, "message": "心跳成功", "online": True}
