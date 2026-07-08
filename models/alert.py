"""
models/alert.py - 告警规则与告警记录模型

核心表：
  • AlertRule: 告警规则（阈值配置、触发条件、告警级别）
  • AlertRecord: 告警触发记录（历史告警、确认状态、处理流程）

告警级别定义：
  P0 - 紧急：服务不可用，需立即处理
  P1 - 高：业务受损，需尽快处理
  P2 - 中：存在风险，需关注
  P3 - 低：提示信息，可稍后处理
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, Boolean, Text, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
import enum


class AlertLevel(str, enum.Enum):
    """告警级别（与业界标准对齐）"""
    P0 = "P0"   # 紧急
    P1 = "P1"   # 高
    P2 = "P2"   # 中
    P3 = "P3"   # 低


class AlertStatus(str, enum.Enum):
    """告警处理状态"""
    TRIGGERED = "triggered"      # 已触发
    ACKNOWLEDGED = "acknowledged" # 已确认
    RESOLVED = "resolved"        # 已解决
    SUPPRESSED = "suppressed"     # 已抑制（静默）


class AlertRule(Base):
    """告警规则表"""
    __tablename__ = "alert_rules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    rule_name = Column(String(128), nullable=False, comment="规则名称")
    # 规则适用范围：device_code为空则对所有设备生效
    target_device_code = Column(String(64), nullable=True, index=True, comment="目标设备编码，空=全局")
    # 监控字段：temperature / humidity / voltage / signal_strength / cpu_usage / memory_usage
    metric = Column(String(32), nullable=False, comment="监控指标字段名")
    # 比较操作符：> / < / >= / <= / == / !=
    operator = Column(String(8), nullable=False, comment="比较操作符")
    threshold = Column(Float, nullable=False, comment="阈值")
    alert_level = Column(Enum(AlertLevel), nullable=False, comment="告警级别")
    is_enabled = Column(Boolean, default=True, comment="规则是否启用")
    is_global = Column(Boolean, default=False, comment="是否为全局规则")
    # 抑制：同一设备同一规则多少秒内不重复告警
    cooldown_seconds = Column(Integer, default=300, comment="告警冷却时间(秒)")
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class AlertRecord(Base):
    """告警记录表"""
    __tablename__ = "alert_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True)
    device_code = Column(String(64), nullable=False, index=True, comment="设备编码（冗余存储，便于查询）")
    rule_id = Column(Integer, ForeignKey("alert_rules.id"), nullable=True)
    alert_level = Column(Enum(AlertLevel), nullable=False, comment="告警级别")
    alert_status = Column(Enum(AlertStatus), default=AlertStatus.TRIGGERED, comment="告警状态")
    metric = Column(String(32), nullable=False, comment="触发指标")
    trigger_value = Column(Float, nullable=False, comment="触发时的实际值")
    threshold_value = Column(Float, nullable=False, comment="触发阈值")
    alert_message = Column(String(512), nullable=False, comment="告警消息")
    acknowledged_at = Column(DateTime, nullable=True, comment="确认时间")
    acknowledged_by = Column(String(128), nullable=True, comment="确认人")
    resolved_at = Column(DateTime, nullable=True, comment="解决时间")
    resolved_by = Column(String(128), nullable=True, comment="解决人")
    resolution_note = Column(Text, nullable=True, comment="处理备注")
    created_at = Column(DateTime, default=datetime.now, index=True, comment="触发时间")
