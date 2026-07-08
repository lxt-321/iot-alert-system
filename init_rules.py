"""
init_rules.py - 初始化告警规则（示例数据）
运行一次即可：python init_rules.py
"""
from database import SessionLocal, init_database
from models.alert import AlertRule, AlertLevel

def create_default_rules():
    init_database()
    db = SessionLocal()
    try:
        rules = [
            # 全局规则
            AlertRule(rule_name="温度过高告警", metric="temperature", operator=">", threshold=80.0,
                      alert_level=AlertLevel.P0, is_global=True, cooldown_seconds=300),
            AlertRule(rule_name="电压偏低告警", metric="voltage", operator="<", threshold=190.0,
                      alert_level=AlertLevel.P1, is_global=True, cooldown_seconds=300),
            AlertRule(rule_name="CPU过载告警", metric="cpu_usage", operator=">", threshold=90.0,
                      alert_level=AlertLevel.P2, is_global=True, cooldown_seconds=600),
            AlertRule(rule_name="内存过高告警", metric="memory_usage", operator=">", threshold=85.0,
                      alert_level=AlertLevel.P3, is_global=True, cooldown_seconds=600),
            AlertRule(rule_name="信号弱告警", metric="signal_strength", operator="<", threshold=-100.0,
                      alert_level=AlertLevel.P2, is_global=True, cooldown_seconds=600),
            # 设备专属规则
            AlertRule(rule_name="SENSOR-001高温告警", target_device_code="SENSOR-001",
                      metric="temperature", operator=">", threshold=75.0,
                      alert_level=AlertLevel.P1, cooldown_seconds=180),
            AlertRule(rule_name="SENSOR-003电压监控", target_device_code="SENSOR-003",
                      metric="voltage", operator="<", threshold=200.0,
                      alert_level=AlertLevel.P1, cooldown_seconds=300),
        ]

        for rule in rules:
            existing = db.query(AlertRule).filter(
                AlertRule.rule_name == rule.rule_name
            ).first()
            if not existing:
                db.add(rule)

        db.commit()
        print("[OK] Default alert rules created")
    finally:
        db.close()


if __name__ == "__main__":
    create_default_rules()
