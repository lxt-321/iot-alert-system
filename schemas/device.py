"""
schemas/device.py - 设备相关 Pydantic 请求/响应模型

为什么用Pydantic？
  - 自动数据校验（类型/范围/必填），拒绝脏数据
  - 自动生成OpenAPI Schema，Swagger文档自动更新
  - 请求/响应类型清晰，IDE自动补全，开发效率高
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Literal


# ── 设备注册/认证 ────────────────────────────────────────
class DeviceRegisterRequest(BaseModel):
    device_code: str = Field(..., min_length=1, max_length=64, description="设备唯一编码")
    device_name: str = Field(..., min_length=1, max_length=128, description="设备名称")
    device_type: Literal["sensor", "controller", "gateway", "camera", "actuator"] = Field(..., description="设备类型")
    location: Optional[str] = Field(None, max_length=256, description="安装位置")
    description: Optional[str] = Field(None, description="设备描述")


class DeviceRegisterResponse(BaseModel):
    device_id: int
    device_code: str
    device_name: str
    token: str
    token_expire_hours: int
    message: str


# ── 设备状态上报 ────────────────────────────────────────
class DeviceStatusReportRequest(BaseModel):
    temperature: Optional[float] = Field(None, ge=-100, le=200, description="温度(°C)")
    humidity: Optional[float] = Field(None, ge=0, le=100, description="相对湿度(%)")
    voltage: Optional[float] = Field(None, ge=0, description="电压(V)")
    signal_strength: Optional[int] = Field(None, ge=-120, le=0, description="信号强度(dBm)")
    cpu_usage: Optional[float] = Field(None, ge=0, le=100, description="CPU使用率(%)")
    memory_usage: Optional[float] = Field(None, ge=0, le=100, description="内存使用率(%)")
    extra_data: Optional[str] = Field(None, description="额外JSON数据")


class DeviceStatusReportResponse(BaseModel):
    code: int = 200
    message: str
    alerts_triggered: int = Field(default=0, description="本次触发的告警数量")


# ── 设备查询 ────────────────────────────────────────────
class DeviceResponse(BaseModel):
    id: int
    device_code: str
    device_name: str
    device_type: str
    location: Optional[str]
    description: Optional[str]
    is_active: bool
    is_online: bool = False  # 从Redis查
    last_seen_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class DeviceStatusResponse(BaseModel):
    device_code: str
    device_name: str
    device_type: str
    is_online: bool
    last_seen_at: Optional[datetime]
    temperature: Optional[float]
    humidity: Optional[float]
    voltage: Optional[float]
    signal_strength: Optional[int]
    cpu_usage: Optional[float]
    memory_usage: Optional[float]
    reported_at: Optional[datetime]


class DeviceListResponse(BaseModel):
    total: int
    devices: list[DeviceResponse]


# ── 设备心跳 ────────────────────────────────────────────
class HeartbeatRequest(BaseModel):
    pass  # 无需参数，Token已携带设备身份
