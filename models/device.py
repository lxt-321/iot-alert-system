"""
models/device.py - 设备数据模型

核心表：
  • Device: 设备档案（注册信息、认证Token、类型等）
  • DeviceStatus: 设备最新状态快照（温度/湿度/电压/信号强度）

设计思路：
  - DeviceStatus 记录最新一条状态，避免状态表无限膨胀
  - 历史状态可通过设备上报时额外写入一张 status_history 表扩展
  - online_status 通过 Redis 缓存（每次心跳刷新TTL），
    数据库仅记录最后活跃时间
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, Boolean, Text, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
import enum


class DeviceStatusEnum(str, enum.Enum):
    """设备在线状态枚举"""
    ONLINE = "online"
    OFFLINE = "offline"


class Device(Base):
    """设备档案表"""
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    device_code = Column(String(64), unique=True, nullable=False, index=True, comment="设备唯一编码")
    device_name = Column(String(128), nullable=False, comment="设备名称")
    device_type = Column(String(32), nullable=False, comment="设备类型：sensor/controller/gateway")
    token = Column(String(256), nullable=False, comment="设备认证Token（JWT）")
    token_expire_at = Column(DateTime, nullable=True, comment="Token过期时间")
    location = Column(String(256), nullable=True, comment="设备安装位置")
    description = Column(Text, nullable=True, comment="设备描述")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_at = Column(DateTime, default=datetime.now, comment="注册时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    last_seen_at = Column(DateTime, nullable=True, comment="最后活跃时间")

    # 关联最新状态（一个设备对应一条最新状态）
    latest_status = relationship("DeviceStatus", back_populates="device", uselist=False)


class DeviceStatus(Base):
    """设备最新状态快照表"""
    __tablename__ = "device_status"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True)
    # ── 传感器数据字段（可根据设备类型扩展） ──────────────
    temperature = Column(Float, nullable=True, comment="温度(°C)")
    humidity = Column(Float, nullable=True, comment="相对湿度(%)")
    voltage = Column(Float, nullable=True, comment="电压(V)")
    signal_strength = Column(Integer, nullable=True, comment="信号强度(dBm)")
    cpu_usage = Column(Float, nullable=True, comment="CPU使用率(%)")
    memory_usage = Column(Float, nullable=True, comment="内存使用率(%)")
    # ── 通用字段 ────────────────────────────────────────
    extra_data = Column(Text, nullable=True, comment="额外JSON数据（扩展用）")
    reported_at = Column(DateTime, default=datetime.now, comment="上报时间")
    ip_address = Column(String(64), nullable=True, comment="上报来源IP")

    device = relationship("Device", back_populates="latest_status")
