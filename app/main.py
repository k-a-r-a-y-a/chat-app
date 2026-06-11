from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastapi import FastAPI, WebSocket, WebSocketDisconnect  # type: ignore[import]
else:
    try:
        from fastapi import FastAPI, WebSocket, WebSocketDisconnect
    except Exception:  # pragma: no cover
        raise RuntimeError(
            "fastapi is required to run this application. Install with: pip install fastapi[all]"
        )
from fastapi.staticfiles import StaticFiles  # type: ignore[import]
from fastapi.responses import HTMLResponse  # type: ignore[import]
from app.connection_manager import ConnectionManager
from app.pubsub import RedisPubSub
from app.models import ChatMessage, MessageType

logging.basicConfig(level=logging.INFO)
manager = ConnectionManager()
pubsub: RedisPubSub | None = None

async def _on_redis_message(room: str, raw: str) -> None:
    """Called by Redis when a message arrives from ANY server instance."""
    await manager.broadcast(room, raw)

def get_pubsub() -> RedisPubSub:
    if pubsub is None:
        raise RuntimeError("Redis pubsub is not initialized")
    return pubsub

@asynccontextmanager
async def lifespan(app: FastAPI):
    global pubsub
    pubsub = RedisPubSub(on_message=_on_redis_message)
    await pubsub.start()
    yield
    await pubsub.stop()

app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def root():
    with open("static/index.html") as f:
        return HTMLResponse(f.read())

@app.websocket("/ws/{room}/{username}")
async def websocket_endpoint(ws: WebSocket, room: str, username: str):
    await manager.connect(room, ws)
    
    # Broadcast join event
    join_msg = ChatMessage(
        type=MessageType.JOIN, room=room, user=username,
        text=f"{username} joined the room"
    ).with_timestamp().to_json()
    await get_pubsub().publish(room, join_msg)

    try:
        while True:
            raw = await ws.receive_text()
            try:
                msg = ChatMessage.from_json(raw)
            except Exception:
                await ws.send_text(ChatMessage(
                    type=MessageType.ERROR, room=room, user="system",
                    text="Invalid message format"
                ).with_timestamp().to_json())
                continue
            
            # Broadcast to Redis -> All Servers -> All Clients
            validated = msg.with_timestamp().to_json()
            await get_pubsub().publish(room, validated)
            
    except WebSocketDisconnect:
        await manager.disconnect(room, ws)
        leave_msg = ChatMessage(
            type=MessageType.LEAVE, room=room, user=username,
            text=f"{username} left the room"
        ).with_timestamp().to_json()
        await get_pubsub().publish(room, leave_msg)

@app.get("/health")
async def health():
    return {"status": "ok"}