import asyncio
from collections import defaultdict
from fastapi import WebSocket  # type: ignore[import]
import logging

logger = logging.getLogger(__name__)

class ConnectionManager:
    def __init__(self) -> None:
        # room_id → set of connected WebSockets
        self._rooms: dict[str, set[WebSocket]] = defaultdict(set)
        self._lock = asyncio.Lock()

    async def connect(self, room: str, ws: WebSocket) -> None:
        await ws.accept()
        async with self._lock:
            self._rooms[room].add(ws)
            logger.info(f"connect room={room} total={len(self._rooms[room])}")

    async def disconnect(self, room: str, ws: WebSocket) -> None:
        async with self._lock:
            self._rooms[room].discard(ws)
            if not self._rooms[room]:
                del self._rooms[room]
            logger.info(f"disconnect room={room}")

    async def broadcast(self, room: str, message: str, exclude: WebSocket | None = None) -> None:
        """Send message to all connections in a room, skipping disconnected ones."""
        async with self._lock:
            recipients = set(self._rooms.get(room, set()))
            dead: list[WebSocket] = []
            for ws in recipients:
                if ws is exclude:
                    continue
                try:
                    await ws.send_text(message)
                except Exception:
                    dead.append(ws)
            if dead:
                async with self._lock:
                    for ws in dead:
                        self._rooms[room].discard(ws)