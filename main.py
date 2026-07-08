"""
main.py - FastAPI 应用入口

启动方式：
  直接运行：python main.py
  或：uvicorn main:app --reload --host 0.0.0.0 --port 8000

访问地址：
  API文档：http://localhost:8000/docs  （Swagger UI）
  管理后台：http://localhost:8000/admin  （Web前端）
  WebSocket：ws://localhost:8000/ws
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from contextlib import asynccontextmanager
import json

from database import init_database
from api import devices, alerts, stats
from websocket_manager import ws_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    print("[START] IoT Alert Management System starting...")
    try:
        init_database()
        print("[OK] Database initialized")
    except Exception as e:
        print(f"[WARN] Database init failed: {e}, will retry on first access")
    yield
    print("[BYE] Application closed")


# ── FastAPI 应用 ────────────────────────────────────────
app = FastAPI(
    title="IoT设备状态上报与告警管理系统",
    description=(
        "## 功能模块\n"
        "- 设备注册与认证（Token-based）\n"
        "- 设备状态定时上报（温度/湿度/电压/信号/CPU/内存）\n"
        "- 告警规则引擎（阈值规则 + Redis冷却）\n"
        "- 告警全生命周期管理（触发→确认→解决）\n"
        "- WebSocket实时推送（无刷新告警）\n"
        "- 设备在线状态追踪（心跳+Redis TTL）\n"
        "- 仪表盘统计数据"
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# CORS：允许前端跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # 生产环境建议限制为具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(devices.router)
app.include_router(alerts.router)
app.include_router(stats.router)

# 挂载管理后台静态文件
admin_dir = Path(__file__).parent / "admin"
if admin_dir.exists():
    app.mount("/admin", StaticFiles(directory=str(admin_dir), html=True), name="admin")


# ── WebSocket 端点 ──────────────────────────────────────
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket连接，供管理后台实时接收告警推送"""
    await ws_manager.connect(websocket)
    try:
        while True:
            # 保持连接，客户端心跳可发ping，服务端响应pong
            data = await websocket.receive_text()
            # 简单回显或处理客户端消息
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)


# ── 根路径：重定向到Swagger文档 ───────────────────────────
@app.get("/", tags=["首页"])
def root():
    return {
        "message": "IoT设备状态上报与告警管理系统 API",
        "docs": "/docs",
        "admin": "/admin",
        "websocket": "ws://host:port/ws",
    }


# ── 健康检查 ────────────────────────────────────────────
@app.get("/health", tags=["系统"])
def health_check():
    return {
        "status": "healthy",
        "connections": ws_manager.connection_count,
    }


# ── 启动 ────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    import yaml
    from pathlib import Path

    cfg_path = Path("config.yaml")
    if cfg_path.exists():
        with open(cfg_path, "r", encoding="utf-8") as f:
            cfg = yaml.safe_load(f)
        host = cfg["app"].get("host", "0.0.0.0")
        port = cfg["app"].get("port", 8000)
        debug = cfg["app"].get("debug", False)
    else:
        host, port, debug = "0.0.0.0", 8000, True

    print(f"""
╔══════════════════════════════════════════════╗
║   IoT 告警管理系统  v1.0.0                    ║
║   API文档：http://localhost:{port}/docs        ║
║   管理后台：http://localhost:{port}/admin      ║
╚══════════════════════════════════════════════╝
""")
    uvicorn.run("main:app", host=host, port=port, reload=debug)
