<p align="center"><img src="cover.png" alt="IoT Alert System" width="100%"></p>

![IoT Alert System](docs/cover.png)

![System Architecture](docs/architecture.png)

<p align="center">
  <img src="https://github-readme-stats.vercel.app/api?username=lxt-321&show_icons=true&theme=tokyonight&hide_border=true" height="180"/>
  <img src="https://github-readme-stats.vercel.app/api/top-langs/?username=lxt-321&layout=compact&theme=tokyonight&hide_border=true" height="180"/>
</p>

![GitHub Stats](https://github-readme-stats.vercel.app/api?username=lxt-321&show_icons=true&theme=tokyonight)
![Top Langs](https://github-readme-stats.vercel.app/api/top-langs/?username=lxt-321&layout=compact&theme=tokyonight)
![Visitor](https://visitcount.itsvg.in/api?id=lxt-321)

# IoT 设备状态上报与告警管理后台

<div align="center">

**基于 FastAPI + MySQL + Redis 构建的物联网设备监控与告警系统**

[功能特性](#-功能特性) · [快速开始](#-快速开始) · [API 文档](#-核心api接口) · [架构设计](#-架构设计) · [面试问答](#-面试问答)

</div>

---

> 🎓 河北农业大学 · 物联网工程专业 · 2026 届 · 应聘：腾讯软件开发-后台开发

---

## 📌 项目概述

一个完整的物联网设备状态监控与告警管理后台系统，支持：
- ✅ 设备注册/认证（JWT Token）
- ✅ 设备状态定时上报（温度/湿度/电压/信号/CPU/内存）
- ✅ 告警规则引擎（阈值规则 + Redis冷却）
- ✅ 告警全生命周期管理（触发→确认→解决）
- ✅ WebSocket实时推送（无刷新告警）
- ✅ 设备在线状态追踪（心跳 + Redis TTL）
- ✅ 管理后台（Web界面）
- ✅ 仪表盘统计

---

## 🏗️ 技术栈

| 层次 | 技术 | 说明 |
|------|------|------|
| 后台框架 | **FastAPI** (Python 3.10+) | 高性能、自动OpenAPI文档 |
| 数据库 | **MySQL** 8.0+ | 关系型数据持久化 |
| 缓存/消息 | **Redis** | 设备在线状态、告警冷却时间 |
| 实时通信 | **WebSocket** | 告警实时推送 |
| 前端 | **原生 HTML + JS** | 轻量管理后台（无框架依赖） |
| 部署 | **Docker + Docker Compose** | 一键部署（可选） |

---

## 🚀 快速启动

### 方式一：手动运行（推荐学习）

**1. 安装依赖**
```bash
cd D:\my_project\iot-alert-system
pip install -r requirements.txt
```

**2. 配置 MySQL**
确保 MySQL 服务运行中，并在 `config.yaml` 中填入你的密码：
```yaml
database:
  password: "你的MySQL密码"   # ← 改这里
```

**3. 配置 Redis**（可选，Redis不可用时系统降级运行）
```
Redis 默认 localhost:6379，如需修改在 config.yaml 中配置
```

**4. 初始化数据库**
```bash
python init_rules.py
```
> 自动创建数据库 `iot_alert_db` 和所有数据表，并插入默认告警规则

**5. 启动后台服务**
```bash
python main.py
```
> 服务运行在 http://localhost:8000

**6. 启动设备模拟器（新开一个终端）**
```bash
python device_simulator.py
```
> 模拟10台设备，每5秒上报一次状态，第15次上报时会触发温度告警

**7. 访问**
- 📖 API文档：http://localhost:8000/docs
- 🖥️ 管理后台：http://localhost:8000/admin

---

### 方式二：Docker部署（生产环境推荐）

```bash
docker-compose up -d
```

---

## 📂 项目结构

```
iot-alert-system/
├── config.yaml          # 配置文件（数据库/Redis/安全配置）
├── requirements.txt     # Python依赖
├── main.py              # FastAPI 应用入口
├── database.py          # 数据库连接与初始化
├── websocket_manager.py # WebSocket连接管理器
├── device_simulator.py  # 设备模拟器（演示用）
├── init_rules.py        # 初始化告警规则
├── models/              # SQLAlchemy 数据模型
│   ├── device.py        # Device / DeviceStatus 表
│   └── alert.py         # AlertRule / AlertRecord 表
├── schemas/             # Pydantic 请求/响应模型
├── api/                 # API路由
│   ├── devices.py       # 设备注册/状态上报/心跳
│   ├── alerts.py        # 告警规则/记录管理
│   └── stats.py         # 仪表盘统计
├── services/            # 业务逻辑层
│   ├── alert_engine.py  # 告警规则引擎
│   └── device_tracker.py# 设备在线状态追踪
├── admin/
│   └── index.html       # 管理后台页面
├── Dockerfile
└── docker-compose.yml
```

---

## 🔑 核心API接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/devices/register` | 设备注册，获取Token |
| GET | `/api/devices` | 查询所有设备 |
| GET | `/api/devices/{code}` | 查询单个设备 |
| POST | `/api/devices/status/report` | **设备状态上报** |
| POST | `/api/devices/heartbeat` | 设备心跳 |
| POST | `/api/alerts/rules` | 创建告警规则 |
| GET | `/api/alerts/rules` | 查询告警规则 |
| GET | `/api/alerts/records` | 查询告警记录 |
| POST | `/api/alerts/records/{id}/acknowledge` | 确认告警 |
| POST | `/api/alerts/records/{id}/resolve` | 解决告警 |
| GET | `/api/stats/dashboard` | 仪表盘统计 |

完整文档请访问 http://localhost:8000/docs

---

## 🗄️ 数据库设计

### devices（设备档案表）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键 |
| device_code | VARCHAR(64) | 设备唯一编码 |
| device_name | VARCHAR(128) | 设备名称 |
| device_type | VARCHAR(32) | 设备类型 |
| token | VARCHAR(256) | JWT认证Token |
| location | VARCHAR(256) | 安装位置 |
| is_active | BOOL | 是否启用 |
| last_seen_at | DATETIME | 最后活跃时间 |

### device_status（设备最新状态表）
| 字段 | 类型 | 说明 |
|------|------|------|
| temperature | FLOAT | 温度(°C) |
| humidity | FLOAT | 湿度(%) |
| voltage | FLOAT | 电压(V) |
| signal_strength | INT | 信号强度(dBm) |
| cpu_usage | FLOAT | CPU使用率(%) |
| memory_usage | FLOAT | 内存使用率(%) |
| reported_at | DATETIME | 上报时间 |

### alert_rules（告警规则表）
| 字段 | 类型 | 说明 |
|------|------|------|
| metric | VARCHAR(32) | 监控指标 |
| operator | VARCHAR(8) | 比较操作符 |
| threshold | FLOAT | 触发阈值 |
| alert_level | ENUM | P0/P1/P2/P3 |
| cooldown_seconds | INT | 冷却时间(秒) |

### alert_records（告警记录表）
| 字段 | 类型 | 说明 |
|------|------|------|
| alert_status | ENUM | triggered/acknowledged/resolved |
| trigger_value | FLOAT | 触发时的实际值 |
| acknowledged_at | DATETIME | 确认时间 |
| resolved_at | DATETIME | 解决时间 |

---

## 🔍 面试重点说明

### Q: 告警冷却机制怎么实现的？
**A:** 使用Redis记录每次告警触发的时间戳，key格式为 `alert:cooldown:{rule_id}:{device_code}`，TTL设置为`cooldown_seconds`。同一规则同一设备在冷却期内重复触发会被忽略，避免告警风暴。

### Q: 设备在线状态怎么判断？
**A:** 设备心跳接口每被调用一次，就刷新Redis中对应key的TTL（60秒）。超过60秒没有心跳，key自动过期，即判定为离线。数据库只记录`last_seen_at`用于审计。

### Q: 告警规则引擎怎么设计的？
**A:** 采用策略模式，将 `>、<、>=、<=、==、!=` 六种操作符映射到Python的operator模块函数，动态调用比较函数实现判断。规则支持全局和设备专属两种作用域。

### Q: WebSocket在项目中的作用？
**A:** 管理后台通过WebSocket长连接订阅告警事件。当告警触发时，服务端主动推送告警到所有在线管理端，无需轮询，延迟低、资源占用少。

---

## 👤 作者信息

- **姓名**：李小腾
- **学校**：河北农业大学 · 物联网工程专业
- **届次**：2026 届本科
- **联系方式**：17332417984
- **求职意向**：腾讯 · 软件开发-后台开发

---


