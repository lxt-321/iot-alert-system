"""
device_simulator.py - 物联网设备模拟器

功能：
  模拟10台虚拟设备，定期向后台上报状态数据
  支持模拟正常数据、异常高温、电压波动等场景

使用场景：
  1. 启动后台后，运行此脚本即可看到告警触发效果
  2. 打开 http://localhost:8000/docs 查看API
  3. 打开 http://localhost:8000/admin 查看管理后台

运行：
  python device_simulator.py
"""
import requests
import json
import time
import random
from datetime import datetime

BASE_URL = "http://localhost:8000"
HEADERS = {"Content-Type": "application/json"}

# ── 设备配置：10台模拟设备 ───────────────────────────────
SIMULATED_DEVICES = [
    {"code": "SENSOR-001", "name": "工厂车间温度传感器", "type": "sensor"},
    {"code": "SENSOR-002", "name": "仓库环境监测器", "type": "sensor"},
    {"code": "SENSOR-003", "name": "机房温湿度探头", "type": "sensor"},
    {"code": "SENSOR-004", "name": "生产线控制器-A", "type": "controller"},
    {"code": "SENSOR-005", "name": "生产线控制器-B", "type": "controller"},
    {"code": "GATEWAY-001", "name": "边缘网关-东区", "type": "gateway"},
    {"code": "GATEWAY-002", "name": "边缘网关-西区", "type": "gateway"},
    {"code": "CAMERA-001", "name": "监控摄像头-大门", "type": "camera"},
    {"code": "CAMERA-002", "name": "监控摄像头-仓库", "type": "camera"},
    {"code": "ACTUATOR-001", "name": "智能执行器-1号", "type": "actuator"},
]

# 存储各设备Token
device_tokens = {}


def register_all_devices():
    """批量注册所有模拟设备"""
    print("=" * 50)
    print("📡 开始注册模拟设备...")
    for cfg in SIMULATED_DEVICES:
        resp = requests.post(
            f"{BASE_URL}/api/devices/register",
            headers=HEADERS,
            json={
                "device_code": cfg["code"],
                "device_name": cfg["name"],
                "device_type": cfg["type"],
                "location": f"位置-{cfg['code'][-3:]}",
                "description": f"模拟{cfg['type']}设备",
            },
        )
        if resp.status_code == 200:
            data = resp.json()
            device_tokens[cfg["code"]] = data["token"]
            print(f"  ✅ {cfg['code']} 注册成功")
        elif resp.status_code == 409:
            print(f"  ⚠️ {cfg['code']} 已存在，跳过注册")
        else:
            print(f"  ❌ {cfg['code']} 注册失败: {resp.text}")
    print(f"📡 注册完成，共 {len(device_tokens)} 台设备\n")


def generate_sensor_data(device_code: str, step: int):
    """
    根据设备类型生成模拟传感器数据
    关键设计：第15次上报时SENSOR-001触发高温告警，演示告警功能
    """
    base_temp = 45.0  # 基准温度
    base_humidity = 55.0
    base_voltage = 220.0
    base_signal = -75
    base_cpu = 35.0
    base_mem = 45.0

    # SENSOR-001 在第15次上报时温度飙升至95°C（触发告警）
    if device_code == "SENSOR-001" and step == 15:
        temperature = 95.0  # 超过告警阈值80°C
    else:
        temperature = round(base_temp + random.gauss(0, 5), 2)

    # SENSOR-003 在第20次上报时电压异常
    if device_code == "SENSOR-003" and step == 20:
        voltage = 185.0  # 低电压告警
    else:
        voltage = round(base_voltage + random.gauss(0, 8), 2)

    return {
        "temperature": max(0, min(120, temperature)),
        "humidity": round(max(0, min(100, base_humidity + random.gauss(0, 3))), 2),
        "voltage": round(max(0, voltage), 2),
        "signal_strength": int(max(-120, min(0, base_signal + random.randint(-5, 5)))),
        "cpu_usage": round(max(0, min(100, base_cpu + random.gauss(0, 8))), 2),
        "memory_usage": round(max(0, min(100, base_mem + random.gauss(0, 5))), 2),
    }


def report_loop(interval_seconds: int = 5):
    """循环上报主函数"""
    step = 0
    while True:
        step += 1
        print(f"\n{'─' * 50}")
        print(f"📤 第 {step} 轮状态上报 | {datetime.now().strftime('%H:%M:%S')}")

        for cfg in SIMULATED_DEVICES:
            token = device_tokens.get(cfg["code"])
            if not token:
                continue

            data = generate_sensor_data(cfg["code"], step)
            resp = requests.post(
                f"{BASE_URL}/api/devices/status/report",
                headers={**HEADERS, "Authorization": f"Bearer {token}"},
                json=data,
            )

            status = "✅" if resp.status_code == 200 else "❌"
            msg = resp.json() if resp.status_code == 200 else resp.text
            alerts_count = msg.get("alerts_triggered", 0) if resp.status_code == 200 else 0
            print(f"  {status} {cfg['code']:15s} T={data['temperature']:5.1f}°C "
                  f"V={data['voltage']:5.1f}V "
                  f"{'⚠️ 触发告警!' if alerts_count else '正常'}")

        time.sleep(interval_seconds)


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════╗
║    IoT设备模拟器 v1.0                        ║
║    确保后台服务已启动：python main.py        ║
╚══════════════════════════════════════════════╝
    """)
    try:
        register_all_devices()
        if device_tokens:
            print("🔄 开始循环上报（每5秒一次，按Ctrl+C停止）...")
            report_loop(interval_seconds=5)
        else:
            print("❌ 没有设备注册成功，请检查后台服务是否运行")
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到后台服务，请确保 main.py 已启动")
    except KeyboardInterrupt:
        print("\n👋 模拟器已停止")
