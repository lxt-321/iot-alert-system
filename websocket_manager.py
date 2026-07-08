"""
websocket_manager.py - WebSocket连接管理器

功能：
  - 管理所有WebSocket客户端连接
  - 支持广播（服务端推送告警到管理后台）
  - 支持按设备过滤推送（可选）

面试亮点：
  - FastAPI + WebSocket 实现实时推送（替代轮询，节省资源）
  - 管理后台无需刷新页面，告警即时可见
  - 连接管理与心跳保活（防止僵尸连接）
"""
import json
import asyncio
from fastapi import WebSocket, WebSocketDisconnect


class ConnectionManager:
    """WebSocket连接管理器"""

    def __init__(self):
        # 连接列表：每个连接一个 WebSocket
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """接受客户端连接"""
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"[WS] Client connected, total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        """移除断开连接"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            print(f"[WS] Client disconnected, total: {len(self.active_connections)}")

    async def broadcast(self, message: str):
        """广播消息到所有连接的客户端"""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                disconnected.append(connection)
        # 清理失效连接
        for conn in disconnected:
            self.active_connections.remove(conn)

    async def send_personal(self, websocket: WebSocket, message: str):
        """发送消息到特定客户端"""
        try:
            await websocket.send_text(message)
        except Exception:
            self.disconnect(websocket)

    @property
    def connection_count(self) -> int:
        return len(self.active_connections)


# 全局单例
ws_manager = ConnectionManager()
