# IoT设备状态上报与告警管理后台 - 项目说明文档

> 河北农业大学 · 物联网工程专业 · 2026届毕业设计

---

## 一、项目概述

### 1.1 项目背景

随着物联网技术的快速发展，海量设备的状态监控与异常告警成为工业互联网的核心需求。本项目设计并实现了一套完整的物联网设备状态上报与告警管理后台系统，支持多种物联网设备的状态数据采集、实时告警、告警全生命周期管理等功能。

### 1.2 核心功能

| 模块 | 功能点 |
|------|--------|
| 设备管理 | 设备注册、Token认证、设备CRUD、设备在线状态追踪 |
| 状态采集 | 多指标上报（温度/湿度/电压/信号/CPU/内存）、心跳保活 |
| 告警引擎 | 阈值规则匹配、告警分级（P0-P3）、Redis冷却防风暴 |
| 告警处理 | 告警确认、告警解决、处理备注、全流程追溯 |
| 实时推送 | WebSocket长连接、告警实时推送至管理端 |
| 数据统计 | 设备在线统计、告警分布统计、仪表盘展示 |
| 管理后台 | Web管理界面、设备列表、告警规则管理 |

---

## 二、技术架构

### 2.1 技术选型

| 层次 | 技术选型 | 选型理由 |
|------|---------|----------|
| 后台框架 | FastAPI (Python 3.10+) | 高性能异步框架，自动OpenAPI文档，类型安全 |
| 数据库 | MySQL 8.0 | 关系型数据持久化，支持事务与复杂查询 |
| 缓存/消息 | Redis | 设备在线状态存储、告警冷却时间、Pub/Sub |
| 实时通信 | WebSocket | 双向长连接，告警实时推送至管理端 |
| 前端 | 原生 HTML5 + CSS3 + JavaScript | 零框架依赖，轻量化，面试重点突出业务逻辑 |
| 部署 | Docker + Docker Compose | 一键部署，容器化隔离环境 |

### 2.2 系统架构图

```
┌──────────────┐     HTTP POST          ┌──────────────────┐
│  物联网设备   │ ────────────────────▶ │   FastAPI 后台   │
│  (模拟器)    │   Authorization:      │                  │
│              │   Bearer <device_token>│  • JWT设备认证    │
└──────────────┘                        │  • 状态上报API   │
                                        │  • 告警规则引擎  │
┌──────────────┐   REST + WebSocket     │  • WS实时推送   │
│  Web管理后台  │ ◀─────────────────── │                  │
│  (HTML/JS)  │                        └────────┬─────────┘
└──────────────┘                                 │
                                        ┌────────▼─────────┐
                                        │    MySQL 8.0    │
                                        │  (设备/告警数据) │
                                        └─────────────────┘
                                        ┌─────────────────┐
                                        │     Redis       │
                                        │ (在线状态/冷却) │
                                        └─────────────────┘
```

---

## 三、数据库设计

### 3.1 ER图设计

```
┌─────────────────┐       ┌──────────────────┐
│   devices       │       │  device_status   │
│─────────────────│ 1:1  │──────────────────│
│ id (PK)        │───────│ id (PK)          │
│ device_code     │       │ device_id (FK)   │
│ device_name    │       │ temperature      │
│ device_type    │       │ humidity         │
│ token          │       │ voltage          │
│ last_seen_at   │       │ signal_strength  │
└─────────────────┘       │ cpu_usage       │
        │                  │ memory_usage    │
        │ 1:N              └──────────────────┘
        ▼                 
┌─────────────────┐       ┌──────────────────┐
│  alert_rules    │       │  alert_records   │
│─────────────────│ 1:N  │──────────────────│
│ id (PK)         │───────│ id (PK)          │
│ rule_name       │       │ device_id (FK)   │
│ metric          │       │ rule_id (FK)    │
│ operator        │       │ alert_level      │
│ threshold       │       │ alert_status     │
│ alert_level     │       │ trigger_value    │
│ cooldown_seconds│       │ alert_message    │
└─────────────────┘       └──────────────────┘
```

### 3.2 核心表结构

**devices（设备档案表）**
| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| device_code | VARCHAR(64) | UNIQUE, NOT NULL, INDEX | 设备唯一编码 |
| device_name | VARCHAR(128) | NOT NULL | 设备名称 |
| device_type | VARCHAR(32) | NOT NULL | sensor/controller/gateway/camera/actuator |
| token | VARCHAR(256) | NOT NULL | JWT认证Token |
| token_expire_at | DATETIME | | Token过期时间 |
| location | VARCHAR(256) | | 安装位置 |
| is_active | BOOL | DEFAULT TRUE | 是否启用 |
| last_seen_at | DATETIME | | 最后活跃时间 |
| created_at | DATETIME | DEFAULT NOW | 注册时间 |

**device_status（设备最新状态表）**
| 字段 | 类型 | 说明 |
|------|------|------|
| temperature | FLOAT | 温度(°C)，范围-100~200 |
| humidity | FLOAT | 相对湿度(%)，范围0~100 |
| voltage | FLOAT | 电压(V) |
| signal_strength | INT | 信号强度(dBm)，范围-120~0 |
| cpu_usage | FLOAT | CPU使用率(%) |
| memory_usage | FLOAT | 内存使用率(%) |
| extra_data | TEXT | 扩展字段（JSON格式） |
| reported_at | DATETIME | 上报时间 |

**alert_rules（告警规则表）**
| 字段 | 类型 | 说明 |
|------|------|------|
| rule_name | VARCHAR(128) | 规则名称 |
| target_device_code | VARCHAR(64) | 目标设备，空=全局规则 |
| metric | VARCHAR(32) | 监控指标字段名 |
| operator | VARCHAR(8) | 比较操作符 |
| threshold | FLOAT | 触发阈值 |
| alert_level | ENUM | P0/P1/P2/P3 |
| is_global | BOOL | 是否全局规则 |
| cooldown_seconds | INT | 告警冷却时间（防风暴） |

**alert_records（告警记录表）**
| 字段 | 类型 | 说明 |
|------|------|------|
| alert_status | ENUM | triggered→acknowledged→resolved |
| trigger_value | FLOAT | 触发时的实际值 |
| threshold_value | FLOAT | 触发阈值 |
| acknowledged_at | DATETIME | 确认时间 |
| acknowledged_by | VARCHAR(128) | 确认人 |
| resolved_at | DATETIME | 解决时间 |
| resolved_by | VARCHAR(128) | 解决人 |
| resolution_note | TEXT | 处理备注 |

---

## 四、核心功能实现

### 4.1 设备认证机制（JWT Token）

```
设备注册流程：
1. 设备发送 device_code + device_name + device_type 到注册接口
2. 后台生成 JWT Token，Payload = { device_code, device_type, exp }
3. Token 通过 HS256 算法签名，有效期30天
4. 设备每次上报状态时在 Header 携带：Authorization: Bearer <token>
5. 后台验签后解析 device_code，确认设备身份

优势：
  - 无状态认证：服务端无需存储Session，适合分布式部署
  - 防篡改：Token内容由签名保护
  - 过期机制：Token过期需重新注册，防止被盗用
```

### 4.2 告警规则引擎设计

```
触发流程：
1. 设备上报状态数据 POST /api/devices/status/report
2. 告警引擎加载所有 is_enabled=True 的规则
3. 匹配作用域：全局规则（is_global=True）或设备专属规则
4. 提取监控指标值，调用对应比较函数（> / < / >= / <= / == / !=）
5. 判断触发条件：
   - Redis查询 cooldown_key是否存在 → 冷却中则跳过
   - 比较成功 → 创建 AlertRecord → 设置Redis冷却TTL
6. 提交数据库事务，通过WebSocket广播告警

告警冷却机制（防告警风暴）：
  - 问题：高频率触发告警会导致告警轰炸，影响判断
  - 方案：Redis记录 cooldown:rule_id:device_code，TTL=cooldown_seconds
  - 效果：冷却期内同一规则同一设备不会重复触发告警
```

### 4.3 设备在线状态追踪

```
心跳机制：
  - 设备定期调用 POST /api/devices/heartbeat
  - 后台更新 Redis key = device:online:{device_code}，TTL=60秒
  - 管理后台查询Redis判断在线状态
  - 超过60秒无心跳，Redis key自动过期 → 判定为离线

设计优势：
  - Redis TTL自动管理，无需额外清理任务
  - 查询性能O(1)，适合海量设备
  - 数据库仅记录 last_seen_at 用于审计追溯
```

### 4.4 WebSocket实时推送

```
推送场景：
  1. 设备状态上报触发告警 → 实时推送告警详情到管理端
  2. 设备心跳上线 → 实时更新管理端设备在线状态

实现方式：
  - 管理后台建立 WebSocket 长连接 ws://host:port/ws
  - 服务端 ConnectionManager 管理所有连接
  - 告警触发时遍历所有连接，异步发送 JSON 消息
  - 管理前端收到消息后展示 Toast 通知，无需刷新页面

优势对比：
  - 轮询（Polling）：浪费资源，延迟高，服务器压力大
  - WebSocket：服务端主动推送，延迟低，资源占用少
```

---

## 五、API接口设计

### 5.1 设备管理接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | `/api/devices/register` | 设备注册 | 无 |
| GET | `/api/devices` | 查询设备列表 | 无 |
| GET | `/api/devices/{code}` | 查询单个设备 | 无 |
| PUT | `/api/devices/{code}` | 更新设备信息 | 无 |
| DELETE | `/api/devices/{code}` | 删除设备 | 无 |
| POST | `/api/devices/status/report` | **状态上报** | Bearer Token |
| POST | `/api/devices/heartbeat` | 心跳保活 | Bearer Token |

### 5.2 告警接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/alerts/rules` | 创建告警规则 |
| GET | `/api/alerts/rules` | 查询告警规则 |
| PUT | `/api/alerts/rules/{id}` | 更新告警规则 |
| DELETE | `/api/alerts/rules/{id}` | 删除告警规则 |
| GET | `/api/alerts/records` | 查询告警记录（分页） |
| POST | `/api/alerts/records/{id}/acknowledge` | 确认告警 |
| POST | `/api/alerts/records/{id}/resolve` | 解决告警 |

### 5.3 统计接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/stats/dashboard` | 仪表盘统计数据 |

---

## 六、项目亮点（面试重点）

### 亮点一：告警冷却机制（Redis TTL防告警风暴）

大量设备同时告警时，同一规则的告警会在短时间内重复触发，造成告警轰炸。本系统通过Redis记录每次告警触发的时间戳，TTL设置为冷却时间（默认300秒），冷却期内同一规则同一设备不会重复告警。

### 亮点二：JWT无状态认证

设备认证采用JWT Token，服务端无需存储Session，支持水平扩展。Token包含设备身份和过期时间，防篡改、可验证。

### 亮点三：策略模式实现告警比较

告警规则引擎将六种比较操作符（>、<、>=、<=、==、!=）映射为Python标准operator模块的函数对象，动态调用，无需写大量if-else分支，代码简洁易扩展。

### 亮点四：WebSocket替代轮询

管理后台通过WebSocket长连接实时接收告警推送，相比轮询（每5秒请求一次），延迟从5秒降低到毫秒级，服务器负载大幅降低。

### 亮点五：数据库设计规范化

四张表（devices、device_status、alert_rules、alert_records）通过外键关联，支持设备与告警的全生命周期管理，索引覆盖主要查询字段。

---

## 七、部署说明

### 7.1 环境要求
- Python 3.10+
- MySQL 8.0+
- Redis 6.0+（可选，Redis不可用时系统降级运行）

### 7.2 快速启动

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置数据库密码（修改 config.yaml）
# database.password: "你的MySQL密码"

# 3. 初始化数据库和告警规则
python init_rules.py

# 4. 启动后台服务
python main.py

# 5. 启动设备模拟器（新终端）
python device_simulator.py
```

### 7.3 访问地址
- API文档：http://localhost:8000/docs
- 管理后台：http://localhost:8000/admin

---

## 八、后续扩展方向

| 扩展方向 | 说明 |
|---------|------|
| MQTT协议支持 | 替代HTTP，支持海量设备低功耗上报 |
| 消息队列 | 引入Kafka/RabbitMQ解耦，提高并发能力 |
| 告警通知 | 接入企业微信/钉钉/PagerDuty推送 |
| 数据可视化 | 接入Grafana展示设备时序数据 |
| 分布式部署 | Redis/MySQL主从复制 + 多实例FastAPI |

---

## 九、作者信息

- **姓名**：李小腾
- **学校**：河北农业大学 · 物联网工程专业
- **届次**：2026届本科毕业生
- **求职意向**：腾讯 · 软件开发-后台开发方向

---

> 💡 **面试提示**：本项目涉及的每一个知识点（JWT、Redis TTL、告警引擎、WebSocket）都可能成为面试追问点，建议重点理解以下问题：
> 1. JWT的缺点是什么？（无状态导致的Token无法立即失效）
> 2. Redis过期key的删除策略？（惰性删除+定期删除）
> 3. FastAPI和Flask的核心区别？（异步 vs 同步）
> 4. SQLAlchemy的Session生命周期管理？
